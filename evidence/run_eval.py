#!/usr/bin/env python3
"""Run the Same Go evaluation (evidence/EVAL_PLAN.md).

  python3 -I evidence/run_eval.py reference [build]    # harness check: original code must pass
  python3 -I evidence/run_eval.py run none|docs|ours [build]   # one condition, test slice
                                                      # ("build": the building slice, for writing the page)
  python3 -I evidence/run_eval.py report                # pass rates and paired intervals

Each task shows the model a package's path, doc comment, exported API (bodies
removed) and test names; the model writes the package; `gno test` grades it with
the original tests. Needs gno v1.9.0 (GNOROOT at its source), go, and
ANTHROPIC_API_KEY in evidence/.env (written by ./keys.sh env; never printed).
"""
import csv, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GNOROOT = os.environ.get("GNOROOT", os.path.expanduser("~/src/gno"))
GNO = shutil.which("gno") or os.path.expanduser("~/.gno/bin/gno")
DATA = os.path.join(HERE, "data")
RUNS = os.path.join(DATA, "runs")
MODEL = os.environ.get("EVAL_MODEL", "claude-sonnet-5-5")
DOCS = ["docs/resources/go-gno-compatibility.md", "docs/resources/effective-gno.md", "docs/resources/gno-interrealm.md"]


SLICE = "test"


def tasks():
    d = json.load(open(os.path.join(DATA, "tasks.json")))
    return [t for t in d["tasks"] if t["slice"] == SLICE]


def runfile(name):
    return os.path.join(RUNS, (name if SLICE == "test" else f"{SLICE}-{name}") + ".jsonl")


def pkg_files(t):
    return sorted(glob.glob(os.path.join(GNOROOT, t["dir"], "**", "*.gno"), recursive=True))


def is_test(p):
    return p.endswith("_test.gno") or p.endswith("_filetest.gno")


def task_text(t):
    srcs = [p for p in pkg_files(t) if not is_test(p) and os.path.dirname(p) == os.path.join(GNOROOT, t["dir"])]
    api = subprocess.run([os.path.join(HERE, "sigs", "sigs")] + srcs, check=True, capture_output=True, text=True).stdout
    tests = []
    for p in pkg_files(t):
        if p.endswith("_test.gno"):
            tests += re.findall(r"^func (Test\w+)\(", open(p).read(), re.M)
    names = [os.path.basename(p) for p in srcs]
    return (f"Package path: {t['pkgpath']}\nSource files to write: {', '.join(names)}\n\n"
            f"Package doc and exported API (bodies removed):\n{api}\n"
            f"Tests that must pass (hidden): {', '.join(tests) or '(filetests only)'}\n"), names


def context(cond):
    if cond == "none":
        return ""
    if cond == "docs":
        return "\n\n".join(open(os.path.join(GNOROOT, p)).read() for p in DOCS)
    if cond == "ours":
        out = subprocess.run([GNO, "run", "-expr", 'println(Render("llms.txt"))', os.path.join(ROOT, "realm", "samego")],
                             capture_output=True, text=True, env={**os.environ, "GNOROOT": GNOROOT})
        if out.returncode != 0:
            sys.exit("could not render our page: " + out.stderr[-500:])
        return out.stdout
    sys.exit("unknown condition " + cond)


KEY_NAME = "ANTHROPIC_API_KEY"


def ask(system, user):
    """One answer, streamed (long answers can outlast a plain request). Retries
    on rate limits, overload and dropped connections. Returns the text and the
    API's stop reason: "max_tokens" means the model used the whole output budget
    (thinking included), and that answer is graded as it stands."""
    global KEY_NAME
    keys = {}
    for line in open(os.path.join(HERE, ".env")):
        name, _, value = line.partition("=")
        keys[name.strip()] = value.strip().strip('"')
    body = json.dumps({"model": MODEL, "max_tokens": 16000, "system": system, "stream": True,
                       "messages": [{"role": "user", "content": user}]}).encode()
    for attempt in range(6):
        req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, headers={
            "x-api-key": keys[KEY_NAME], "anthropic-version": "2023-06-01", "content-type": "application/json"})
        try:
            parts, done, stop = [], False, None
            with urllib.request.urlopen(req, timeout=300) as r:
                for raw in r:
                    line = raw.decode("utf-8", "replace").strip()
                    if not line.startswith("data: "):
                        continue
                    ev = json.loads(line[6:])
                    if ev.get("type") == "content_block_delta" and ev["delta"].get("type") == "text_delta":
                        parts.append(ev["delta"]["text"])
                    elif ev.get("type") == "message_delta":
                        stop = ev["delta"].get("stop_reason") or stop
                    elif ev.get("type") == "message_stop":
                        done = True
                    elif ev.get("type") == "error":
                        raise ConnectionError(ev["error"].get("message", "stream error"))
            if not done:
                # The connection closed before the answer finished: a partial
                # answer would be graded as the model's, so ask again.
                raise ConnectionError("stream ended before message_stop")
            return "".join(parts), stop
        except urllib.error.HTTPError as e:
            msg = e.read().decode()
            # The same model through a second key, only when the first has no credit left.
            if "credit balance is too low" in msg and KEY_NAME == "ANTHROPIC_API_KEY" and "ANTHROPIC_API_KEY_BACKUP" in keys:
                KEY_NAME = "ANTHROPIC_API_KEY_BACKUP"
                print("main API key out of credit; using the backup key", file=sys.stderr, flush=True)
                continue
            if e.code in (429, 500, 529) and attempt < 5:
                time.sleep(20 * (attempt + 1))
                continue
            raise SystemExit(f"API error {e.code}: {msg[:300]}")
        except (TimeoutError, ConnectionError, urllib.error.URLError, OSError) as e:
            if attempt < 5:
                time.sleep(20 * (attempt + 1))
                continue
            raise SystemExit(f"connection failed: {e}")


def grade(t, files):
    """files: {name: source} for the non-test files. Returns (passed, tail of output)."""
    with tempfile.TemporaryDirectory() as tmp:
        dst = os.path.join(tmp, "pkg")
        shutil.copytree(os.path.join(GNOROOT, t["dir"]), dst)
        for p in glob.glob(os.path.join(dst, "*.gno")):
            if not is_test(p):
                os.remove(p)
        for name, src in files.items():
            open(os.path.join(dst, os.path.basename(name)), "w").write(src)
        open(os.path.join(tmp, "gnowork.toml"), "w").close()
        try:
            r = subprocess.run([GNO, "test", "./pkg/..."], cwd=tmp, capture_output=True, text=True, timeout=300,
                               env={**os.environ, "GNOROOT": GNOROOT})
        except subprocess.TimeoutExpired:
            return False, "timeout"
        return r.returncode == 0, (r.stdout + r.stderr)[-1500:]


def parse(answer):
    files = {}
    for m in re.finditer(r"//\s*file:\s*(\S+\.gno)\s*\n```(?:gno|go)?\n(.*?)```", answer, re.S):
        files[m.group(1)] = m.group(2)
    if not files:
        for m in re.finditer(r"```(?:gno|go)\n(.*?)```", answer, re.S):
            fm = re.search(r"//\s*file:\s*(\S+\.gno)", m.group(1))
            if fm:
                files[fm.group(1)] = m.group(1)
    return files


SYSTEM = ("You write Gno, the smart-contract language of Gno.land (an interpreted version of Go). "
          "Write the complete source of the package described, so that its hidden tests pass. "
          "Reply with each source file as a line `// file: <name>.gno` followed by a ```gno code block. "
          "Write only non-test files.")


def run(cond):
    os.makedirs(RUNS, exist_ok=True)
    ctx = context(cond)
    out_path = runfile(cond)
    done = {json.loads(l)["dir"] for l in open(out_path)} if os.path.exists(out_path) else set()
    ref = {r["dir"]: r for r in map(json.loads, open(runfile("reference")))}
    for t in tasks():
        if t["dir"] in done or not ref.get(t["dir"], {}).get("passed"):
            continue
        text, names = task_text(t)
        user = (f"Reference material:\n<context>\n{ctx}\n</context>\n\n" if ctx else "") + text
        answer, stop = ask(SYSTEM, user)
        files = parse(answer)
        passed, tail = grade(t, files) if files else (False, "no files in answer")
        rec = {"dir": t["dir"], "condition": cond, "model": MODEL, "passed": passed, "files": sorted(files),
               "context_sha256": hashlib.sha256(ctx.encode()).hexdigest(), "context_chars": len(ctx),
               "answer": answer, "stop_reason": stop, "grader_tail": tail}
        with open(out_path, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(cond, t["dir"], "PASS" if passed else "fail", flush=True)


def reference():
    os.makedirs(RUNS, exist_ok=True)
    with open(runfile("reference"), "w") as fh:
        for t in tasks():
            files = {os.path.basename(p): open(p).read() for p in pkg_files(t)
                     if not is_test(p) and os.path.dirname(p) == os.path.join(GNOROOT, t["dir"])}
            passed, tail = grade(t, files)
            fh.write(json.dumps({"dir": t["dir"], "passed": passed, "grader_tail": tail}) + "\n")
            print("reference", t["dir"], "PASS" if passed else "FAIL", flush=True)


def report():
    res = {}
    for cond in ("none", "docs", "ours"):
        p = os.path.join(RUNS, f"{cond}.jsonl")
        if os.path.exists(p):
            for r in map(json.loads, open(p)):
                res.setdefault(r["dir"], {})[cond] = 1 if r["passed"] else 0
    rows = [(d, v) for d, v in sorted(res.items()) if len(v) == 3]
    csv_path = os.path.join(DATA, "results.csv")
    with open(csv_path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["dir", "none", "docs", "ours"])
        for d, v in rows:
            w.writerow([d, v["none"], v["docs"], v["ours"]])
    n = len(rows)
    for cond in ("none", "docs", "ours"):
        k = sum(v[cond] for _, v in rows)
        print(f"{cond}: {k} of {n} pass")
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "interval.py"), "wilson", str(k), str(n)])
    for base in ("docs", "none"):
        print(f"ours - {base}:")
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "interval.py"), "diff", csv_path, "ours", base,
                        "--seed", "20261215", "--draws", "10000"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if sys.argv[-1] == "build":
        SLICE = "build"
        sys.argv.pop()
    if cmd == "reference":
        reference()
    elif cmd == "run" and len(sys.argv) == 3:
        run(sys.argv[2])
    elif cmd == "report":
        report()
    else:
        sys.exit(__doc__)
