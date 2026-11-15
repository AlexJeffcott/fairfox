#!/bin/sh
# Clone LilyGO's modem examples at the pinned commit into vendor/, then apply
# this directory's edits (lilygo.patch). LILYGO_REPO overrides the source, for
# a clone that is already on disk.
set -eu

here=$(cd "$(dirname "$0")" && pwd)
repo=${LILYGO_REPO:-https://github.com/Xinyuan-LilyGO/LilyGo-Modem-Series.git}
commit=a4ca8355afea2041532ee75d9af1075a55798801
dest="$here/vendor/LilyGo-Modem-Series"

if [ -e "$dest" ]; then
  echo "$dest exists. Remove it to set up again." >&2
  exit 1
fi

git clone --quiet "$repo" "$dest"
git -C "$dest" -c advice.detachedHead=false checkout --quiet "$commit"
git -C "$dest" apply "$here/lilygo.patch"
echo "LilyGo-Modem-Series at ${commit%"${commit#???????}"}, lilygo.patch applied: $dest"
