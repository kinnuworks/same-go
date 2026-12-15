#!/usr/bin/env python3
"""Build the task list for the Same Go evaluation (evidence/EVAL_PLAN.md).

A task is one pure package with tests under examples/gno.land/p/ in gnolang/gno at
tag v1.9.0. The exclusion rule and the time split are fixed here, before any model
call:
  - excluded: packages whose files import a realm (gno.land/r/...), chain/banker,
    chain/runtime or testing/ helpers that need a realm, and packages with no
    exported function;
  - test slice: the package directory's first commit is after 2026-06-30;
    building slice: on or before that date.
Writes evidence/data/tasks.json with the commit SHA of the tag. Needs `gh`.
"""
import json, os, re, subprocess, sys

REPO, TAG, CUTOFF = "gnolang/gno", "v1.9.0", "2026-06-30T23:59:59Z"
EXCLUDE = re.compile(r'"(gno\.land/r/[^"]*|chain/banker|chain/runtime|testing/[^"]*)"')
HERE = os.path.dirname(os.path.abspath(__file__))


def gh(path):
    out = subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def main():
    sha = gh(f"repos/{REPO}/commits/{TAG}")["sha"]
    tree = gh(f"repos/{REPO}/git/trees/{sha}?recursive=1")["tree"]
    files = {}
    for t in tree:
        p = t["path"]
        if t["type"] == "blob" and p.startswith("examples/gno.land/p/") and p.endswith(".gno"):
            files.setdefault(os.path.dirname(p), []).append(p)
    tasks = []
    for d, fs in sorted(files.items()):
        if not any(f.endswith("_test.gno") for f in fs):
            continue
        srcs = [f for f in fs if not f.endswith("_test.gno") and not f.endswith("_filetest.gno")]
        if not srcs:
            continue
        excluded = None
        for f in fs:
            blob = subprocess.run(["gh", "api", f"repos/{REPO}/contents/{f}?ref={sha}",
                                   "-H", "Accept: application/vnd.github.raw"],
                                  check=True, capture_output=True, text=True).stdout
            m = EXCLUDE.search(blob)
            if m:
                excluded = m.group(1)
                break
        commits = subprocess.run(["gh", "api", f"repos/{REPO}/commits?path={d}&sha={sha}&per_page=100", "--paginate",
                                  "--jq", ".[].commit.committer.date"],
                                 check=True, capture_output=True, text=True).stdout.split()
        first = min(commits) if commits else None
        tasks.append({"dir": d, "pkgpath": d[len("examples/"):], "files": sorted(fs),
                      "first_commit": first, "excluded": excluded,
                      "slice": None if excluded or not first else ("test" if first > CUTOFF else "build")})
        print(d, first, excluded or "", file=sys.stderr)
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    with open(os.path.join(HERE, "data", "tasks.json"), "w") as fh:
        json.dump({"repo": REPO, "tag": TAG, "sha": sha, "cutoff": CUTOFF, "tasks": tasks}, fh, indent=1)
    n = {k: sum(1 for t in tasks if t["slice"] == k) for k in ("test", "build")}
    print(f"tasks: {len(tasks)} packages, test slice {n['test']}, building slice {n['build']}, "
          f"excluded {sum(1 for t in tasks if t['excluded'])}")


if __name__ == "__main__":
    main()
