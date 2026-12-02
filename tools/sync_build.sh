#!/usr/bin/env bash
# Build machine: sync a chapter edited elsewhere, rebuild its page + PDF, commit and push.
# Usage: tools/sync_build.sh M02_GradientDescent_Training
# Always re-executes the notebook, then rebuilds. Environment: .venv (python 3.13; requirements.txt + tools/requirements.txt)
# Stops with a message at the first problem; nothing is pushed unless every step succeeded.
set -euo pipefail
cd "$(dirname "$0")/.."

CH="${1:?chapter name, e.g. M02_GradientDescent_Training}"
NB="notebooks/$CH.ipynb"
die() { echo "STOP: $*" >&2; exit 1; }
[ -f "$NB" ] || die "$NB not found"

echo "== 1. local changes?"
[ -z "$(git status --porcelain)" ] || { git status --short; die "build machine has uncommitted changes"; }
[ "$(git rev-parse --abbrev-ref HEAD)" = main ] || die "not on main"

echo "== 2. sync"
git fetch -q origin
[ -z "$(git log origin/main..HEAD --oneline)" ] || die "local commits not pushed: $(git log origin/main..HEAD --oneline)"
OLD=$(git rev-parse HEAD)
git pull -q --ff-only
echo "changed files:"; git diff --name-only "$OLD" HEAD | sed 's/^/  /'
git diff --quiet "$OLD" HEAD -- "$NB" && echo "(note: $NB itself did not change)"

echo "== 3. build"
PY=.venv/bin/python
[ -x "$PY" ] || die ".venv missing: conda create -p .venv python=3.13; .venv/bin/pip install -r requirements.txt -r tools/requirements.txt"
$PY tools/run_notebook.py "$NB"
$PY tools/build.py "$NB"
$PY tools/check_page.py "$CH" | tee /dev/stderr | grep -q "OK" || die "check_page did not report OK"

echo "== 4. commit + push"
git add -- "$NB" "html/$CH.html" "pdf/$CH.pdf" "figures/${CH%%_*}" 2>/dev/null || true
if git diff --cached --quiet; then echo "nothing to commit"; exit 0; fi
git commit -q -m "${CH%%_*}: rebuild page and PDF"
git push -q
echo "pushed $(git rev-parse --short HEAD)"
