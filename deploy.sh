#!/usr/bin/env bash
# Deploy the Same Go realm to a Gno.land network and wait until it is live.
#   ./deploy.sh onyx      (testnet, chain onyx-1)
#   ./deploy.sh mainnet   (gnoland-1)
# Uses the key "samego" in .kit/gnokey (never committed). Simulates first, then
# sends with the simulated gas plus a margin.
set -euo pipefail
cd "$(dirname "$0")"
export GNOROOT="${GNOROOT:-$HOME/src/gno}" PATH="$PATH:$HOME/.gno/bin"
case "${1:-}" in
  onyx)    CHAIN=onyx-1;    RPC=https://rpc.latest.testnets.gno.land:443 ;;
  mainnet) CHAIN=gnoland-1; RPC=https://rpc.gno.land:443 ;;
  *) echo "usage: $0 onyx|mainnet" >&2; exit 2 ;;
esac
PKG=gno.land/r/g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3/samego
KEY=(--home .kit/gnokey -insecure-password-stdin)
tx() { cat .kit/gnokey-pass | gnokey maketx addpkg -pkgpath "$PKG" -pkgdir realm/samego \
  -gas-fee "$1" -gas-wanted "$2" -max-deposit 20000000ugnot -chainid "$CHAIN" -remote "$RPC" "${@:3}" "${KEY[@]}" samego; }
echo "simulating $PKG on $CHAIN"
SIM=$(tx 100000ugnot 50000000 -simulate only 2>&1) || { echo "$SIM" >&2; exit 1; }
echo "$SIM" | grep -iE "gas|deposit|fee" || true
USED=$(echo "$SIM" | grep -iE "^GAS USED" | grep -oE "[0-9]+" | head -1)
WANT=$(( ${USED:-20000000} * 12 / 10 ))
FEE=$(( WANT / 1000 + 1 ))
echo "sending with gas-wanted $WANT, fee ${FEE}ugnot"
tx "${FEE}ugnot" "$WANT"
echo "waiting for the package to go live"
for i in $(seq 120); do
  ST=$(gnokey query vm/qpkgmeta_json -data "$PKG" -remote "$RPC" 2>&1 | grep -o '"status":"[a-z]*"' || true)
  echo "$(date +%H:%M:%S) $ST"
  [ "$ST" = '"status":"live"' ] && break
  sleep 30
done
gnokey query vm/qrender -data "$PKG:" -remote "$RPC" | head -12
