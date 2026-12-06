#!/usr/bin/env bash
# Deploys the chiptune package, then the lutebox realm that imports it.
#   KEYPASS_DIR=dir   read the key password from dir/<key> instead of prompting
set -euo pipefail
cd "$(dirname "$0")"
. ./env.sh
ROOT=$(cd ../gno && pwd)

addpkg() { # <dir> <pkgpath> <gas-wanted>
  echo ">> addpkg $2"
  cmd=(gnokey maketx addpkg -pkgdir "$ROOT/$1" -pkgpath "$2"
    -gas-fee "${DEPLOY_FEE:-200000ugnot}" -gas-wanted "$3" -max-deposit 100000000ugnot
    -broadcast -chainid "$CHAINID" -remote "$REMOTE" -home "$GNOKEY_HOME")
  if [ -n "${KEYPASS_DIR:-}" ]; then
    "${cmd[@]}" -insecure-password-stdin "$KEY" < "$KEYPASS_DIR/$KEY"
  else
    "${cmd[@]}" "$KEY"
  fi
}

addpkg p/chiptune "$PKG_P" "${GAS_P:-100000000}"
addpkg r/lutebox  "$PKG_R" "${GAS_R:-120000000}"
echo "Deployed $PKG_R on $NETWORK"
