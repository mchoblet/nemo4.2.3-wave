#!/usr/bin/env bash
# Write the approved changes as patches against pristine NEMO 4.2.3 (src/ and cfgs/ only, no mysrc/),
# one file per commit, for the NEMO forge. Output: upstream/<NNNN>-<subject>.patch
cd "$(git rev-parse --show-toplevel)"
rm -rf upstream && git format-patch -o upstream v4.2.3-pristine..HEAD -- src cfgs
