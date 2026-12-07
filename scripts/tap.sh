#!/usr/bin/env bash
# Homebrew tap, authenticated by TAP_TOKEN.
#   scripts/tap.sh check                  can the token push? changes nothing
#   scripts/tap.sh update VERSION DIR     check, then push DIR/*.rb to Casks/; no-op if unchanged
set -euo pipefail

url=${TAP_URL:-https://x-access-token:${TAP_TOKEN:?TAP_TOKEN is not set}@github.com/dyriavin/homebrew-tap.git}
tap=$(mktemp -d)/tap
git clone -q --depth 1 "$url" "$tap"

# The tap is public, so cloning proves nothing, and the REST API's .permissions is the owner's role, not the token's.
# A dry-run push asks GitHub for write access and sends nothing.
if ! git -C "$tap" push -q --dry-run origin HEAD; then
  echo "::error::TAP_TOKEN cannot push to dyriavin/homebrew-tap. Fix: GitHub > Settings > Developer settings > Fine-grained tokens > this token: Repository access includes dyriavin/homebrew-tap, Permissions > Contents: Read and write. If you made a new token: gh secret set TAP_TOKEN -R dyriavin/limen-mono. Then: gh workflow run tap.yml -R dyriavin/limen-mono -f tag=vX.Y.Z"
  exit 1
fi

case "${1:-}" in
  check) echo "TAP_TOKEN can push to the tap" ;;
  update)
    mkdir -p "$tap/Casks"
    cp "${3:?usage: tap.sh update VERSION DIR}"/*.rb "$tap/Casks/"
    git -C "$tap" add Casks
    git -C "$tap" diff --cached --quiet && { echo "casks unchanged"; exit 0; }
    git -C "$tap" -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" commit -qm "font-limen-mono $2"
    git -C "$tap" push -q origin HEAD
    echo "tap updated to $2" ;;
  *) echo "usage: tap.sh check | update VERSION DIR" >&2; exit 2 ;;
esac
