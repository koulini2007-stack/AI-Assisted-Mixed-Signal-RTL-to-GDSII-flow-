#!/usr/bin/env bash
# usage: signoff/clean_clone.sh <git-url> [stages...]   (default: drc extract lvs pvt)
set -uo pipefail
url=${1:?git url required}; shift
stages=${*:-drc extract lvs pvt}
here=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d); ev="$here/docs/clean_clone_evidence.txt"; mkdir -p "$here/docs"
{
  echo "date: $(date -u +%FT%TZ)"; echo "url: $url"; echo "dir: $tmp/repo"
  git clone -q "$url" "$tmp/repo" || { echo "CLONE: FAIL"; exit 1; }
  cd "$tmp/repo/$(git -C "$here" rev-parse --show-prefix)" || exit 1
  echo "commit: $(git rev-parse HEAD)"
  ngspice -v 2>&1 | grep -m1 ngspice-; magic --version
  if git grep -nE '/home/|/mnt/|/Users/' -- signoff openlane ':!signoff/clean_clone.sh'; then echo "PATHS: FAIL"; else echo "PATHS: PASS"; fi
  python3 signoff/signoff.py $stages report; echo "exit code: $?"
  ref=signoff/reference/pvt_results.csv
  if [ -f "$ref" ]; then
    python3 - "$ref" results/pvt_results.csv <<'PY'
import csv, sys
a, b = (list(csv.DictReader(open(p))) for p in sys.argv[1:3])
def same(x, y):
    try: return abs(float(x) - float(y)) <= max(0.01 * abs(float(x)), 0.005)
    except ValueError: return x == y
ok = len(a) == len(b) and all(r.keys() == s.keys() and all(same(r[k], s[k]) for k in r) for r, s in zip(a, b))
print("REPRODUCE:", "PASS" if ok else "FAIL")
PY
  else echo "REPRODUCE: NOT RUN (commit $ref first)"; fi
} 2>&1 | tee "$ev"
