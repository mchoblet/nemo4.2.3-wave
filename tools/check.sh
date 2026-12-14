#!/usr/bin/env bash
# Type-check the working tree (gfortran -fsyntax-only, no build): upstream form (src/) and a configuration's build (--bs).
# Usage: tools/check.sh [file ...]   (default: the .F90 files changed against HEAD)
set -u
cd "$(git rev-parse --show-toplevel)"
if [ $# -gt 0 ]; then files=("$@"); else
  mapfile -t files < <(git diff --name-only HEAD -- src mysrc | grep -E '\.[Ff]90$')
fi
mapfile -t names < <(for f in "${files[@]}"; do basename "$f"; done | sort -u)
echo "== src (upstream form)";               python3 -I tools/fsyntax.py "${names[@]}"; rc1=$?
echo "== bs (with a configuration's MY_SRC)";       python3 -I tools/fsyntax.py --bs "${names[@]}"; rc2=$?
[ $rc1 -eq 0 ] && [ $rc2 -eq 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; exit 1; }
