#!/usr/bin/env bash
# Deploy Same Go (the samego realm, then its relay realm) to a Gno.land network
# and wait until each package is live.
#   ./deploy.sh onyx|mainnet [suffix]
# With a suffix (v2, say) the packages go to .../samego/v2 and .../samego/v2/relay,
# since a package path can be used only once. Uses the key "samego" in .kit/gnokey
# (never committed). Simulates each package first, then sends with the simulated
# gas plus a margin.
set -euo pipefail
cd "$(dirname "$0")"
export GNOROOT="${GNOROOT:-$HOME/src/gno}" PATH="$PATH:$HOME/.gno/bin"
case "${1:-}" in
  onyx)    CHAIN=onyx-1;    RPC=https://rpc.latest.testnets.gno.land:443 ;;
  mainnet) CHAIN=gnoland-1; RPC=https://rpc.gno.land:443 ;;
  *) echo "usage: $0 onyx|mainnet [suffix]" >&2; exit 2 ;;
esac
ADDR=g1989vursd4ypa488sj6sjcz2xfjamfy7g9j20s3
BASE=gno.land/r/$ADDR/samego
NEW=$BASE${2:+/$2}
KEY=(--home .kit/gnokey -insecure-password-stdin)

# Copy the packages, rewriting their paths when a suffix is given.
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
for p in samego relay; do
  cp -R "realm/$p" "$WORK/$p"
  if [ "$NEW" != "$BASE" ]; then
    grep -rl "$BASE" "$WORK/$p" | while read -r f; do
      sed -i.bak "s#$BASE#$NEW#g" "$f" && rm "$f.bak"
    done
  fi
done

live() { gnokey query vm/qpkgmeta_json -data "$1" -remote "$RPC" 2>&1 | grep -o '"status":"[a-z]*"' || true; }

deploy() { # deploy <pkgpath> <dir>
  local pkg=$1 dir=$2
  if [ "$(live "$pkg")" = '"status":"live"' ]; then echo "$pkg is already live"; return; fi
  tx() { cat .kit/gnokey-pass | gnokey maketx addpkg -pkgpath "$pkg" -pkgdir "$dir" \
    -gas-fee "$1" -gas-wanted "$2" -max-deposit 50000000ugnot -chainid "$CHAIN" -remote "$RPC" "${@:3}" "${KEY[@]}" samego; }
  echo "simulating $pkg on $CHAIN"
  local sim used want fee
  sim=$(tx 300000ugnot 300000000 -simulate only 2>&1) || { echo "$sim" >&2; exit 1; }
  echo "$sim" | grep -iE "gas|deposit|fee|storage" || true
  used=$(echo "$sim" | grep -iE "^GAS USED" | grep -oE "[0-9]+" | head -1)
  want=$(( ${used:-30000000} * 12 / 10 ))
  fee=$(( want / 1000 + 1 ))
  echo "sending with gas-wanted $want, fee ${fee}ugnot"
  tx "${fee}ugnot" "$want"
  echo "waiting for $pkg to go live"
  for i in $(seq 240); do
    st=$(live "$pkg")
    echo "$(date -u +%H:%M:%SZ) $st"
    [ "$st" = '"status":"live"' ] && return
    sleep 30
  done
  echo "$pkg still not live after 2 hours" >&2
  exit 1
}

deploy "$NEW" "$WORK/samego"
deploy "$NEW/relay" "$WORK/relay"
gnokey query vm/qrender -data "$NEW:" -remote "$RPC" | head -12
