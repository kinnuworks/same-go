# Same Go

Same Go checks your Go habits against Gno, live on Gno.land: each one runs in real Go and on the chain, side by side.

Gno.land says that if you can read Go, you can read and write Gno. Same Go makes that checkable. The chain runs every experiment when you open the page, the transaction experiments need a caller and a rollback that only a chain has, and the won't-compile list comes from Gno's own compiler.

- Live on Gno.land testnet (Onyx): link added after deploy
- Live on Gno.land mainnet: link added after deploy

## Try it in 30 seconds

1. Open the page. No wallet needed. The table at the top is computed by the chain as the page loads, with the block height.
2. Click any habit to see real Go's answer, Gno's answer and why they differ.
3. With a Gno wallet, click Visit under "Habits that need a transaction". Your address appears as the caller.
4. Open the `:llms.txt` page for the same results as plain text, ready to paste into an AI coding agent.

## How it uses Gno

| Part | What it does | File |
|---|---|---|
| Experiments | 19 Go habits as small functions, run by the chain on every page view | [realm/samego/experiments.gno](realm/samego/experiments.gno) |
| Real Go's answers | The same snippets run with `go run`; a generator writes the answers into the realm | [go/main.go](go/main.go), [go/gen.py](go/gen.py), [realm/samego/goresults.gno](realm/samego/goresults.gno) |
| Page | `Render(path)` serves the table, one page per habit, the differences only, and plain text for AI agents | [realm/samego/render.gno](realm/samego/render.gno) |
| Transaction experiments | Crossing functions that read the caller with `cur.Previous()`, keep state between transactions, and show a panic undoing a write | [realm/samego/tx.gno](realm/samego/tx.gno) |
| Won't compile | Go code that real Go compiles and Gno's compiler rejects, with the exact `gno lint` error and what to write instead | [compilecheck/](compilecheck), [realm/samego/compileresults.gno](realm/samego/compileresults.gno) |

## Run the checks

You need Go and the Gno tools at v1.9.0 (with `GNOROOT` pointing at a v1.9.0 checkout of github.com/gnolang/gno).

```sh
./check.sh
```

It reruns real Go and diffs its answers, reruns `gno lint` on every won't-compile case and diffs the errors, then runs the realm's tests and filetest.

## Check it yourself

- The realm's source on chain: the `$source` view of the live page (links above).
- Every Gno answer comes from code you can read in `experiments.gno`; every Go answer comes from `go run ./go`.

## What doesn't work yet

- The panic-rollback experiment has only been checked on a real chain once it is deployed; locally the filetest covers Visit and Write.
- Go's answers come from one Go release (go1.27.1) on one machine.
- The plain-text page has not yet been measured with an AI agent; the plan for that test is in [evidence/EVAL_PLAN.md](evidence/EVAL_PLAN.md).
