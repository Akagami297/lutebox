#!/usr/bin/env bash
# Usage: call.sh <key> <Func> [args...]
#   SEND=1000000ugnot   attach coins (for Tip)
#   KEYPASS_DIR=dir     read the key password from dir/<key> instead of prompting
set -euo pipefail
cd "$(dirname "$0")"
. ./env.sh
key=$1; fn=$2; shift 2
args=()
for a in "$@"; do args+=(-args "$a"); done
cmd=(gnokey maketx call -pkgpath "$PKG_R" -func "$fn" "${args[@]}" ${SEND:+-send "$SEND"}
  -gas-fee "$GAS_FEE" -gas-wanted "${GAS:-20000000}" -max-deposit 100000000ugnot
  -broadcast -chainid "$CHAINID" -remote "$REMOTE" -home "$GNOKEY_HOME")
if [ -n "${KEYPASS_DIR:-}" ]; then
  "${cmd[@]}" -insecure-password-stdin "$key" < "$KEYPASS_DIR/$key"
else
  "${cmd[@]}" "$key"
fi
