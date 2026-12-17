#!/usr/bin/env bash
# The checks that prove this project works: tests, typecheck, and the end-to-end script
# that walks the demo path in a real browser against the real API, recording a screen
# video of it. Exits non-zero when anything fails.
#
# Keep it fast enough to run often (a few minutes at most), stop any server it starts
# before it exits, and never make a check pass by skipping, weakening or special-casing it.
set -euo pipefail
cd "$(dirname "$0")"

# For example:
# npm run typecheck
# npm test
# npx playwright test e2e/demo-path.spec.ts   (with video: 'on')

# Evidence labels: once evidence/EVAL_PLAN.md exists, the public text (README, submission text,
# video script) must label every evidence claim for its kind.
if [ -f evidence/EVAL_PLAN.md ] && [ -f evidence_lint.py ]; then
  python3 -I evidence_lint.py
fi

# Same Go: every experiment is written once in snippets/experiments.txt; the Go and
# Gno files generated from it must be the committed ones (both sides run the same code).
export GNOROOT="${GNOROOT:-$HOME/src/gno}" PATH="$PATH:$HOME/.gno/bin"
cp go/experiments_gen.go "${TMPDIR:-/tmp}/experiments_gen.check"
cp realm/samego/experiments.gno "${TMPDIR:-/tmp}/experiments_gno.check"
python3 -I snippets/gen.py
diff -u "${TMPDIR:-/tmp}/experiments_gen.check" go/experiments_gen.go
diff -u "${TMPDIR:-/tmp}/experiments_gno.check" realm/samego/experiments.gno
echo "check.sh: snippets ok"

# Same Go: the Go half of every experiment must run under real Go and match the
# committed results exactly (the realm shows these results next to Gno's).
( cd go && go vet ./... && go run . | diff -u go-results.json - )
echo "check.sh: go side ok"

# The realm: real Go's answers must be the ones go/gen.py writes, then gno lint and
# every test and filetest must pass.
export GNOROOT="${GNOROOT:-$HOME/src/gno}" PATH="$PATH:$HOME/.gno/bin"
cp realm/samego/goresults.gno "${TMPDIR:-/tmp}/goresults.check"
python3 -I go/gen.py   # its own output must already match: a judge who runs it sees no diff
diff -u "${TMPDIR:-/tmp}/goresults.check" realm/samego/goresults.gno
cp realm/samego/compileresults.gno "${TMPDIR:-/tmp}/compileresults.check"
python3 -I compilecheck/gen.py
diff -u "${TMPDIR:-/tmp}/compileresults.check" realm/samego/compileresults.gno
( cd realm && gno lint ./... && gno test ./... )
echo "check.sh: realm ok"
