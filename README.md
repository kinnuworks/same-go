# Same Go

![Same Go: which Go works in Gno? 57 of 63 Go habits give the same answer and 6 differ, plus 20 pieces of Go that won't compile, shown above the live page on gno.land](images/readme-hero.png)

Same Go runs 63 Go habits twice, once in real Go and once on the Gno.land chain, and shows you which ones still give the same answer.

Gno.land says that if you can read Go, you can read and write Gno. Same Go puts that to the test on chain: the realm runs every experiment while the page loads, the transaction experiments need a caller and a rollback that only a chain has, and the list of Go that won't compile comes straight from Gno's own compiler.

- Gno.land testnet (Onyx): https://onyx.testnets.gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego/v7

![The live page: the chain computes the table as it loads, the 6 habits that differ come first, and one click opens a habit with real Go's answer, Gno's answer and the code the chain ran](images/same-go-loop.gif)

## Try it in 30 seconds

1. Open the page. You don't need a wallet. The chain computes the table as the page loads and stamps it with the block height: 57 of the 63 habits give the same answer, and the 6 that don't are listed first. Each habit's page has the code that ran and a note on any difference.
2. Click a habit to see real Go's answer and Gno's answer side by side.
3. Open the [eight-question check](https://onyx.testnets.gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego/v7:quiz). Pick same, differs or won't compile for each habit and send one transaction. The chain scores you by running the experiments again, and your best score goes on the board.
4. With a Gno wallet, click Visit, then Visit through the relay. Go has nothing like this: in Gno a function that changes state can ask who called it, and access checks are built on that answer. The first time you are both the caller and the signer. The second time the caller is the relay realm's address and you are only the signer.
5. Open the [Gno essentials](https://onyx.testnets.gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego/v7:gno) (ufmt, avl.Tree, crossing functions, tests), or the same as [plain text](https://onyx.testnets.gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego/v7:llms.txt), ready to paste into an AI coding agent.

## How it uses Gno

| Part | What it does | File |
|---|---|---|
| Experiments | 63 Go habits, each written once and run by the chain on every page view | [snippets/experiments.txt](snippets/experiments.txt), [realm/samego/experiments.gno](realm/samego/experiments.gno) |
| Real Go's answers | The same snippets, generated into a Go program and run with `go run`; a generator writes the answers into the realm | [snippets/gen.py](snippets/gen.py), [go/](go), [realm/samego/goresults.gno](realm/samego/goresults.gno) |
| Page | `Render(path)` serves the table, one page per habit, the differences, the essentials, the quiz and plain text for AI agents | [realm/samego/render.gno](realm/samego/render.gno) |
| Won't compile | 20 pieces of Go that real Go accepts and Gno's compiler rejects, each with the exact `gno lint` error and what to write instead | [compilecheck/](compilecheck), [realm/samego/compileresults.gno](realm/samego/compileresults.gno) |
| Transaction experiments | Crossing functions that read the caller with `cur.Previous()` and the signer with `unsafe.OriginCaller()`, keep state between transactions, and let a panic undo a write | [realm/samego/tx.gno](realm/samego/tx.gno) |
| Recheck | A crossing function that reruns every experiment inside a transaction and records the result and a sha256 of Gno's answers, so the page shows whether they held from block to block and across chain upgrades | [realm/samego/recheck.gno](realm/samego/recheck.gno) |
| Relay realm | A second realm whose only job is to call Same Go, so you can watch the caller change | [realm/relay/relay.gno](realm/relay/relay.gno) |
| Eight-question check | A `gno-form` that calls `Quiz`; Gno's half of each answer is run again when you answer and compared with real Go's recorded answer; best scores are kept in an `avl.Tree` and a sorted top ten | [realm/samego/quiz.gno](realm/samego/quiz.gno) |
| Gno essentials | ufmt and avl.Tree run live, plus the rules a Go developer can't guess, each naming the test or transaction that checks it | [realm/samego/essentials.gno](realm/samego/essentials.gno) |

## Run the checks

You need Go and the Gno tools at v1.9.0, with `GNOROOT` pointing at a v1.9.0 checkout of github.com/gnolang/gno.

```sh
./check.sh
```

[![check](https://github.com/kinnuworks/same-go/actions/workflows/check.yml/badge.svg)](https://github.com/kinnuworks/same-go/actions/workflows/check.yml) GitHub Actions runs it on every push, on a clean machine with Go 1.27.1 and the Gno tools built from the v1.9.0 tag.

It regenerates both halves of every experiment from `snippets/experiments.txt` and diffs them, reruns real Go and diffs its answers, reruns `gno lint` and `go vet` on every won't-compile case and diffs the errors, then runs the realms' tests and filetests.

To run your own copy locally: `gnodev local ./realm/samego ./realm/relay` (with `GNOROOT` set as above), then open http://localhost:8888/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego. `./deploy.sh` is the maintainer's script: it publishes under our address with our key.

## Check it yourself

- Every check, run on a clean machine on every push: [GitHub Actions](https://github.com/kinnuworks/same-go/actions/workflows/check.yml).
- The realm's source on chain: add `$source` to the page URL.
- Every Gno answer comes from code in `experiments.gno`, and every Go answer from `go run ./go`. Both are generated from the same snippet file, and `./check.sh` fails if they drift apart.
- Our own test transactions on Onyx (chain `onyx-1`), all from the deployer key:
  - Visit, direct: height 1883360, tx `0N9A66a/azZlPSu1vkh0Xv8v+YyZW3frIXepS7g1Yoc=`. Caller and signer are both the deployer.
  - Visit through the relay: height 1883361, tx `kykIGwKh3CQLcqpzme+S2WrDCkha5oR/92U/fsmZSew=`. The caller is the relay realm (`g1sf6q4qp9wh7gxh94ff9nnpsx9kyl54nw5wdtug`); the signer is still the deployer.
  - The eight-question check: height 1883359, tx `cwuSyNrLhXmjsyY0slOjvqWxkMHhqLIMWHPrkNIuVuk=` (6 of 8, two wrong on purpose so the card lists them).
  - PanicAfterWrite: height 1883371, tx `D//5IGsjeZIEUPoOe2sCdBGEmkEL1u1Fk9fs3N7536w=`, failed with "this panic undoes the write above it". Write, sent twice (heights 1883363 and 1883364, the second tx `KQyK3NazeM+OdMl3OqqccGRFnPcy5gF8ExWepWpHCgo=`), stayed written. The page reads `undone` 0, `writes` 2.
  - Recheck, twice: heights 1883366 and 1883373 (tx `3YdQBr3MMkF+zAq7lX28LxwgtE35Yz4fxsfKXrdIXwg=`). Both recorded 57 of 63 and the same sha256 of Gno's answers, `95fac9c04fbd`.

## What doesn't work yet

- Go's answers come from one Go release (go1.27.1) on one machine.
- The quiz form needs a Gno wallet (or gnokey) to send the transaction. Reading every page needs nothing.
- Whether the plain-text page helps an AI model write Gno is being measured now; the plan, fixed before any run, is in [evidence/EVAL_PLAN.md](evidence/EVAL_PLAN.md).
