# Same Go

Same Go runs 63 Go habits twice, once in real Go and once on the Gno.land chain, and shows you which ones still give the same answer.

Gno.land says that if you can read Go, you can read and write Gno. Same Go puts that to the test on chain: the realm runs every experiment while the page loads, the transaction experiments need a caller and a rollback that only a chain has, and the list of Go that won't compile comes straight from Gno's own compiler.

- Gno.land testnet (Onyx): https://onyx.testnets.gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego/v5

## Try it in 30 seconds

1. Open the page. You don't need a wallet. The chain computes the table as the page loads and stamps it with the block height: 57 of the 63 habits give the same answer, and the 6 that don't are listed first. Each habit's page has the code that ran and a note on any difference.
2. Click a habit to see real Go's answer and Gno's answer side by side.
3. Open the [eight-question check](https://onyx.testnets.gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego/v5:quiz). Pick same, differs or won't compile for each habit and send one transaction. The chain scores you by running the experiments again, and your best score goes on the board.
4. With a Gno wallet, click Visit, then Visit through the relay. Go has nothing like this: in Gno a function that changes state can ask who called it, and access checks are built on that answer. The first time you are both the caller and the signer. The second time the caller is the relay realm's address and you are only the signer.
5. Open the [Gno essentials](https://onyx.testnets.gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego/v5:gno) (ufmt, avl.Tree, crossing functions, tests), or the same as [plain text](https://onyx.testnets.gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego/v5:llms.txt), ready to paste into an AI coding agent.

## How it uses Gno

| Part | What it does | File |
|---|---|---|
| Experiments | 63 Go habits, each written once and run by the chain on every page view | [snippets/experiments.txt](snippets/experiments.txt), [realm/samego/experiments.gno](realm/samego/experiments.gno) |
| Real Go's answers | The same snippets, generated into a Go program and run with `go run`; a generator writes the answers into the realm | [snippets/gen.py](snippets/gen.py), [go/](go), [realm/samego/goresults.gno](realm/samego/goresults.gno) |
| Page | `Render(path)` serves the table, one page per habit, the differences, the essentials, the quiz and plain text for AI agents | [realm/samego/render.gno](realm/samego/render.gno) |
| Won't compile | 19 pieces of Go that real Go accepts and Gno's compiler rejects, each with the exact `gno lint` error and what to write instead | [compilecheck/](compilecheck), [realm/samego/compileresults.gno](realm/samego/compileresults.gno) |
| Transaction experiments | Crossing functions that read the caller with `cur.Previous()` and the signer with `unsafe.OriginCaller()`, keep state between transactions, and let a panic undo a write | [realm/samego/tx.gno](realm/samego/tx.gno) |
| Relay realm | A second realm whose only job is to call Same Go, so you can watch the caller change | [realm/relay/relay.gno](realm/relay/relay.gno) |
| Eight-question check | A `gno-form` that calls `Quiz`; Gno's half of each answer is run again when you answer and compared with real Go's recorded answer; best scores are kept in an `avl.Tree` and a sorted top ten | [realm/samego/quiz.gno](realm/samego/quiz.gno) |
| Gno essentials | ufmt and avl.Tree run live, plus the rules a Go developer can't guess, each naming the test or transaction that checks it | [realm/samego/essentials.gno](realm/samego/essentials.gno) |

## Run the checks

You need Go and the Gno tools at v1.9.0, with `GNOROOT` pointing at a v1.9.0 checkout of github.com/gnolang/gno.

```sh
./check.sh
```

It regenerates both halves of every experiment from `snippets/experiments.txt` and diffs them, reruns real Go and diffs its answers, reruns `gno lint` and `go vet` on every won't-compile case and diffs the errors, then runs the realms' tests and filetests.

To run your own copy locally: `gnodev ./realm/samego ./realm/relay`, then open http://localhost:8888/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego. `./deploy.sh` is the maintainer's script: it publishes under our address with our key.

## Check it yourself

- The realm's source on chain: add `$source` to the page URL.
- Every Gno answer comes from code in `experiments.gno`, and every Go answer from `go run ./go`. Both are generated from the same snippet file, and `./check.sh` fails if they drift apart.
- Our own test transactions on Onyx (chain `onyx-1`), all from the deployer key:
  - Visit, direct: height 1880326, tx `DdW27Tia4gAFpaUNYDo6B1fnyazOI/zsG1nzZG1uKHY=`. Caller and signer are both the deployer.
  - Visit through the relay: height 1880327, tx `SjDQVK+lYMsERwV2PPiZ0NuNGlnJlK9MC9QxfGtnU0k=`. The caller is the relay realm (`g1zg6y5el7drwguvca2md8rgs5nfv6rny6z5mhn4`); the signer is still the deployer.
  - The eight-question check: height 1880328, tx `6fkTt/QDNHcnJbV0N7zi4zevqwuYg5KyJPRWA8nwOgs=` (6 of 8, two wrong on purpose so the card lists them).
  - PanicAfterWrite: height 1880332, tx `y/P0wvrlEN9h5REp+9ZmzyuMTBFgUsHa73as5oxRVz8=`, failed with "this panic undoes the write above it". Write, sent twice (the second at height 1880343, tx `nb3EMuYNQNSIDw2+GiK3XS0PUB3z1QrBsaDj/RH1DJM=`), stayed written. The page now reads `undone` 0, `writes` 2.

## What doesn't work yet

- Go's answers come from one Go release (go1.27.1) on one machine.
- The quiz form needs a Gno wallet (or gnokey) to send the transaction. Reading every page needs nothing.
- Whether the plain-text page helps an AI model write Gno is being measured now; the plan, fixed before any run, is in [evidence/EVAL_PLAN.md](evidence/EVAL_PLAN.md).
