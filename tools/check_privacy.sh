#!/bin/sh
# Pre-publish privacy check: fails if tracked files contain private addresses, absolute home
# paths, Home Assistant user IDs, tokens, or private keys. Run before tagging a release
# or changing the repository's visibility. Images are checked by looking at them, not here.
#
#   tools/check_privacy.sh
set -u
cd "$(dirname "$0")/.." || exit 2
status=0
check() {  # label, extended regex
  hits=$(git ls-files -z | xargs -0 grep -I -n -E "$2" -- 2>/dev/null | grep -v '^tools/check_privacy.sh:')
  if [ -n "$hits" ]; then
    printf '%s\n%s\n\n' "== $1" "$hits"
    status=1
  fi
}
# 192.168.4.1 is ESPHome's documented setup-network address and is allowed.
check "private IPv4 address" '(^|[^0-9.])(10\.[0-9]+\.[0-9]+\.[0-9]+|172\.(1[6-9]|2[0-9]|3[01])\.[0-9]+\.[0-9]+|192\.168\.([0-35-9]|4\.([02-9]|1[0-9]))[0-9.]*)'
check "absolute home path" '/(Users|home)/[A-Za-z0-9._-]+/'
check "Home Assistant user ID (32 hex)" '(^|[^0-9a-f])[0-9a-f]{32}([^0-9a-f]|$)'
check "private key" 'BEGIN [A-Z ]*PRIVATE KEY'
check "token-like string" '(ghp_|gho_|github_pat_|xox[bp]-|AKIA[0-9A-Z]{16})'
if [ "$status" -eq 0 ]; then echo "privacy check passed"; fi
exit "$status"
