# Shared settings for the Lutebox scripts. Override any variable from the
# environment, e.g. NETWORK=local ./seed.sh
#
#   NETWORK=onyx   Gno.land Onyx testnet (default)
#   NETWORK=local  a gnodev node on 127.0.0.1:26657
NETWORK=${NETWORK:-onyx}
case "$NETWORK" in
  onyx)  REMOTE=${REMOTE:-https://rpc.onyx.testnets.gno.land:443}; CHAINID=${CHAINID:-onyx-1} ;;
  local) REMOTE=${REMOTE:-127.0.0.1:26657}; CHAINID=${CHAINID:-dev} ;;
  *) echo "unknown NETWORK=$NETWORK" >&2; exit 1 ;;
esac
GNOKEY_HOME=${GNOKEY_HOME:-$HOME/.config/gno}
KEY=${KEY:-deployer}             # gnokey key name used to deploy
NS=${NS:-g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8}
PKG_P=gno.land/p/$NS/chiptune
PKG_R=gno.land/r/$NS/lutebox
GAS_FEE=${GAS_FEE:-50000ugnot}      # onyx min gas price is 1ugnot per 1000 gas
