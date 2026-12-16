#!/usr/bin/env bash
# Type-check the working tree with gfortran -fsyntax-only (no build), see tools/fsyntax.py.
# Usage: tools/check.sh [--overlay DIR ...] [file ...]
#   file           .F90 files to report on (default: those changed against HEAD under src/)
#   --overlay DIR  also check as makenemo would build with the MY_SRC directory DIR (repeatable, later ones win)
set -u
cd "$(git rev-parse --show-toplevel)"
overlays=(); files=()
while [ $# -gt 0 ]; do
  case "$1" in
    --overlay) overlays+=(--overlay "$(realpath "$2")"); shift 2 ;;
    *) files+=("$1"); shift ;;
  esac
done
[ ${#files[@]} -eq 0 ] && mapfile -t files < <(git diff --name-only HEAD -- src | grep -E '\.[Ff]90$')
mapfile -t names < <(for f in "${files[@]}"; do basename "$f"; done | sort -u)
echo "== src (upstream form)"; python3 -I tools/fsyntax.py "${names[@]}"; rc1=$?; rc2=0
if [ ${#overlays[@]} -gt 0 ]; then
  echo "== with MY_SRC overlay"; python3 -I tools/fsyntax.py "${overlays[@]}" "${names[@]}"; rc2=$?
fi
[ $rc1 -eq 0 ] && [ $rc2 -eq 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; exit 1; }
