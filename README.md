# Same Go

![Same Go: which Go works in Gno? 57 of 63 Go habits give the same answer and 6 differ, plus 20 pieces of Go that won't compile, shown above the live page on gno.land](images/readme-hero.png)

Same Go runs 63 Go habits twice, once in real Go and once on the Gno.land chain, and shows you which ones still give the same answer.

Gno.land says that if you can read Go, you can read and write Gno. Same Go puts that to the test on chain: the realm runs every experiment while the page loads, the transaction experiments need a caller and a rollback that only a chain has, and the list of Go that won't compile comes straight from Gno's own compiler.

- Gno.land testnet (Onyx): https://onyx.testnets.gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego/v8

![The live page: the chain computes the table as it loads, the 6 habits that differ come first, and one click opens a habit with real Go's answer, Gno's answer and the code the chain ran](images/same-go-loop.gif)

## Try it in 30 seconds

1. Open the page. You don't need a wallet. The chain computes the table as the page loads and stamps it with the block height: 57 of the 63 habits give the same answer, and the 6 that don't are listed first. Each habit's page has the code that ran and a note on any difference.
2. Click a habit to see real Go's answer and Gno's answer side by side.
3. Open the [eight-question check](https://onyx.testnets.gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego/v8:quiz). Pick same, differs or won't compile for each habit and send one transaction. The chain scores you by running the experiments again, and your best score goes on the board.
4. With a Gno wallet, click Visit, then Visit through the relay. Go has nothing like this: in Gno a function that changes state can ask who called it, and access checks are built on that answer. The first time you are both the caller and the signer. The second time the caller is the relay realm's address and you are only the signer.
5. Open your own record at `:you/<your address>`: every Visit, Write, Recheck and quiz try your address sent, counted by the realm.
6. Open the [Gno essentials](https://onyx.testnets.gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego/v8:gno) (ufmt, avl.Tree, crossing functions, tests), or the same as [plain text](https://onyx.testnets.gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego/v8:llms.txt), ready to paste into an AI coding agent.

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
- Every Gno answer is pinned by a test ([realm/samego/pinned_test.gno](realm/samego/pinned_test.gno)), so a chain upgrade that changes one fails the build. The realms have 21 test functions and 8 filetests, and `./check.sh` also reruns real Go and both compilers.
- Our own test transactions on Onyx (chain `onyx-1`), all from the deployer key, on v8:
  - The eight-question check: height 1886048, tx `/35lc5ypG0zqpVUXmasymjPTUcU2C7F2Aa9hiNnkZQM=` (6 of 8, two wrong on purpose so the card lists them; sent with the form's "won't compile" answer).
  - Visit, direct: height 1886050, tx `rGKnToDTI9GlozwEuCB8EUmJWsl45i2sYTZ33mc+sXk=`. Caller and signer are both the deployer.
  - Visit through the relay: height 1886051, tx `A9oL4G5a9Fb6zHqAiQKZ0rWj5ekQYdPtErAhO05t0NE=`. The caller is the relay realm (`g15fn4ayg5fvyf30n0ezwjm3a2udc05kmq8gnecy`); the signer is still the deployer.
  - Write, sent twice (heights 1886052 and 1886053, the second tx `i2Sbo9jD5OfnpeYRggDwYgTg7it8+szD8fz0K4vWiuk=`), stayed written. PanicAfterWrite: height 1886059, tx `lX738cwdBx862Sz0/BO6dbgRtxwq59jTirvKyQ1n2EI=`, failed with "this panic undoes the write above it". The page reads `undone` 0, `writes` 2.
  - Recheck, twice: heights 1886054 and 1886063 (tx `DGVoFpQoD8uvSSYQuf2S2CxaZZgc5jo7PU2Jy45t9tk=`). Both recorded 57 of 63 and the sha256 of Gno's answers `95fac9c04fbd`, the same digest v7 recorded at heights 1883366 and 1883373.

## What doesn't work yet

- Go's answers come from one Go release (go1.27.1) on one machine.
- The quiz form needs a Gno wallet (or gnokey) to send the transaction. Reading every page needs nothing.
- Whether the plain-text page helps an AI model write Gno is being measured now; the plan, fixed before any run, is in [evidence/EVAL_PLAN.md](evidence/EVAL_PLAN.md).

## Credits and licence

Same Go is MIT licensed ([LICENSE](LICENSE)). The realm imports `gno.land/p/nt/avl/v0` from the Gno standard packages, and the page is served by gnoweb, both from [gnolang/gno](https://github.com/gnolang/gno). Real Go's answers come from the Go toolchain (go1.27.1).
