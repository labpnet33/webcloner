#!/usr/bin/env bash
# Unified Linux entrypoint; existing capture engines are not modified.
set -Eeuo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
usage() {
  cat <<'HELP'
Usage:
  bash scripts/capture-universal.sh full URL --out DIR --confirm-authorized [capture-all options] [-- recovery options]
  bash scripts/capture-universal.sh recover URL --out DIR --confirm-authorized [recover-assets options]

full: run existing Playwright/Wget/Browsertrix, then recover missing static
      dependencies from the Playwright manifest. Engine errors stay visible.
recover: use seed lists or existing manifests without recapturing pages.
For recovery options: python3 scripts/recover-assets.py --help
For full capture options: bash scripts/capture-all.sh --help

Only authorized public static data. No authentication or access-control bypass.
HELP
}
if [[ $# == 0 || "$1" == --help || "$1" == -h ]]; then usage; exit 0; fi
mode="$1"; shift
command -v python3 >/dev/null || { echo 'Python 3.9+ required' >&2; exit 2; }
if [[ "$mode" == recover ]]; then
  exec python3 "$here/recover-assets.py" "$@"
fi
[[ "$mode" == full && $# -gt 0 ]] || { usage >&2; exit 2; }
url="$1"; shift
out=""; authorized=0; capture=(); recovery=(); extra=0
while (( $# )); do
  if (( extra )); then recovery+=("$1"); shift; continue; fi
  case "$1" in
    --) extra=1; shift;;
    --out) [[ $# -ge 2 ]] || exit 2; out="$2"; shift 2;;
    --confirm-authorized) authorized=1; shift;;
    *) capture+=("$1"); shift;;
  esac
done
[[ -n "$out" && "$authorized" == 1 ]] || { echo 'full requires --out DIR --confirm-authorized' >&2; exit 2; }
# Keep recovery confined to the selected capture directory.
for arg in "${recovery[@]}"; do
  [[ "$arg" != --out && "$arg" != --out=* && "$arg" != --confirm-authorized ]] || { echo 'Recovery output and scope are set by full mode' >&2; exit 2; }
done
capture_status=0; recovery_status=0
bash "$here/capture-all.sh" "$url" --out "$out" "${capture[@]}" || capture_status=$?
if [[ -f "$out/playwright/manifest.json" ]]; then
  python3 "$here/recover-assets.py" "$url" --out "$out/recovery" \
    --confirm-authorized --manifest "$out/playwright/manifest.json" --zip \
    "${recovery[@]}" || recovery_status=$?
else
  echo 'No Playwright manifest; run recover with an authorized seed list instead.' >&2
  recovery_status=2
fi
printf 'Capture exit: %s\nRecovery exit: %s\n' "$capture_status" "$recovery_status"
(( capture_status == 0 && recovery_status == 0 ))
