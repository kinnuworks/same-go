# Evaluation plan

This plan is written and committed before any evaluation run. The commit hash and time of this file show that the question, the data, the baseline and the success rule were fixed before any result existed. If something has to change after a run, the change goes under "Changes after the first run" with its reason, and the original lines stay as they were.

There are no real users in this evaluation. Nobody was recruited, messaged or contacted for it, and our own traffic counts as testing, never as usage.

## Question
Does an AI model write Gno packages that pass their own tests more often when given our plain-text Go-to-Gno page as context than when given the Gno team's published Go-compatibility docs, or nothing?

## Metric and threshold
- Metric: pass rate on the test slice: the share of tasks where the model's package, written in one attempt, passes every test of the original package with `gno test` (gno v1.9.0). A task gives the model the package path, its doc comment and its exported declarations (signatures only, bodies removed), and the names of its tests; the original _test.gno files are used to grade and are never shown.
- Threshold: our page's pass rate is higher than the docs baseline's, paired over the same tasks.
- Interval: 95%, from `python3 evidence/interval.py` (Wilson for k of n, bootstrap for a mean or a difference)

## Data
- Dataset: the pure packages with tests under examples/gno.land/p/ in github.com/gnolang/gno at tag v1.9.0 (120 _test.gno files on 15 Dec 2026), licence: GNO Network General Public License (repo LICENSE.md), downloaded by the rerun, never redistributed. Packages whose tests need a realm, a banker or network access are excluded by a rule fixed in evidence/tasks.py before any model call.
- Version or hash: git tag v1.9.0 of gnolang/gno (released 14 Dec 2026); the rerun records the commit SHA it fetched.
- Harness check (added 15 Dec 2026, before any model call): each task's original code is graded by the same harness first; tasks whose original code fails are dropped. Result: 42 of 46 test-slice tasks kept (4 gnorkle/message packages fail in isolation).
- Split: by time. Test slice: packages whose directory first appears in the repo's history after 30 Jun 2026 (after the model's training cutoff, so it can't have memorised them). Building slice: packages that appear before that date, used only to write and check our page. The test slice's task files are never opened while writing the page.

## Baseline
- Whose: the Gno team's published docs for Go developers, given as context in full at v1.9.0: docs/resources/go-gno-compatibility.md, docs/resources/effective-gno.md and docs/resources/gno-interrealm.md (https://github.com/gnolang/gno/tree/v1.9.0/docs/resources). They report no score; we measure it on the same tasks. A second baseline gets no context at all. Our page is held to no more tokens than the docs baseline.

## Success rule
On the test slice, our page's pass rate beats the docs baseline's, and the low end of the 95% paired-bootstrap interval of the difference (ours minus docs) is above zero. If it isn't, we report the result as it is, and the claim becomes "no measurable gain".

## Models and seeds
- Models: an AI model, the same one for all three conditions, its default sampling (amended 15 Dec 2026 19:40 IST, before any model answer existed: the API rejects a temperature setting for this model, so the first calls of all conditions failed and nothing was recorded), one attempt per task, the same system prompt apart from the context block.
- Seeds: bootstrap seed 20261215; 10,000 resamples.

## How results are reported
Every result names its kind at first mention, gives n, the source, the period and a 95% interval, and links its rerun command and commit. Measured numbers and estimates are kept apart, and failures are shown next to successes.

| Kind | Label at first mention | Travels with the number | Never used for this kind |
|---|---|---|---|
| Replay on public data | Back-test on public data (<dataset>, <years>) | n records, source and licence, period, whose baseline, 95% interval, rerun command and commit | `users`, `patients helped`, `customers`, `pilot`, `deployed with`, `proven`, `clinically validated` |
| Estimate from a replay | Estimate, not an observed result | the assumptions, and the data fields used to price it | `impact achieved`, `saved X hours for users`, `lives saved` |
| Real public system | Test transactions from wallets we control (addresses listed), or replayed in our own forks | counts, links, addresses | `users`, `volume`, `traction` |
| Break test | Our own break test (we tried to make it fail) | what we tried, how many attempts, what broke and what we fixed | `users`, `testers`, `validated` |

The README and the submission text open their evidence section with one line before any number:

> Evidence, stated plainly: no real users yet; it was built for this hackathon. Instead: <a back-test on <dataset> against <published baseline>>, <test transactions from wallets we control>, <our own break test of <the main claim>>. Each one reruns from the repo with one command.

Then one card per claim:

> Claim: <product> <does k of n <cases>> at <budget>.
> Evidence type: <label from the table above>, not real users.
> Data: <dataset, link, licence>, <period>, <n rows>. Baseline: <source> scores <x> on the same split.
> Result: <y> (95% interval <a> to <b>).
> Rerun: `<command>` at commit <hash>. Limits: <historical data, no live behaviour; any specific skew>.

Then a short limits paragraph, in numbers: zero real users, the interval, the data's years, and the next real test, with the metric and threshold that would change the conclusion.

## Changes after the first run
- 15 Dec 2026 19:53 IST, secondary metric added. At this point the "none" and "docs" test-slice runs had started (their pass/fail lines had been seen) and no "ours" answer existed. The primary metric and success rule above are unchanged. Secondary metric: compile rate, the share of tasks where the model's non-test files type-check with `gno lint` on their own (the original tests removed), since tests that reach into package internals can fail for reasons unrelated to the language. Reported with a Wilson interval per condition and the same paired bootstrap (seed 20261215, 10,000 resamples) for ours minus docs; it is reported as secondary and never replaces the primary result.
- 15 Dec 2026 21:09 IST, harness fix, no change to tasks, prompts, metrics or the success rule. The streaming client returned whatever text had arrived when a connection closed early, so some answers were cut off mid-file and graded as the model's work. It now waits for the stream's message_stop event and asks again otherwise. Rows whose answer was empty or had an odd number of code fences were removed from every condition (none 7, docs 8 on the test slice; none 2, docs 3, ours 3 on the building slice; originals kept outside the repo) and are rerun with the fixed client. No "ours" test-slice answer existed at this point.
- 15 Dec 2026 22:02 IST, correction to the note above. A probe found that an answer can also end early because the model spends the whole 16,000-token output budget (set in run_eval.py since the first run), thinking included: the stream then finishes normally with stop reason max_tokens. Some of the removed rows may have been that rather than a dropped connection; the saved rows don't say which. Each removed row was rerun once, whatever its result, and the rerun is the row that counts; no row was removed for its outcome. From this time every new row records the API's stop reason, and an answer that reaches the budget is graded as it stands (empty answers count as failures in every condition).
