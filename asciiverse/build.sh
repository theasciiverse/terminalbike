#!/bin/sh
# Builds the six archives and SHA256SUMS.
#   asciiverse/build.sh dist
set -eu
mkdir -p "$1"
dist=$(cd "$1" && pwd)
cd "$(dirname "$0")/.."
id=terminalbike
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
export CGO_ENABLED=0
while read -r GOOS GOARCH target; do
  export GOOS GOARCH
  ext=
  [ "$GOOS" = windows ] && ext=.exe
  rm -rf "$stage/$target" && mkdir "$stage/$target"
  go build -trimpath -ldflags "-s -w" \
    -o "$stage/$target/$id$ext" .
  cp LICENSE README.md PATCHES.md "$stage/$target/"
  if [ "$GOOS" = windows ]; then
    rm -f "$dist/$id-$target.zip"
    (cd "$stage/$target" && zip -q -r "$dist/$id-$target.zip" .)
  else
    tar -czf "$dist/$id-$target.tar.gz" -C "$stage/$target" .
  fi
done <<'TARGETS'
linux amd64 x86_64-unknown-linux-musl
linux arm64 aarch64-unknown-linux-musl
darwin amd64 x86_64-apple-darwin
darwin arm64 aarch64-apple-darwin
windows amd64 x86_64-pc-windows-msvc
windows arm64 aarch64-pc-windows-msvc
TARGETS
cd "$dist"
sha256sum "$id"-* > SHA256SUMS
cat SHA256SUMS
