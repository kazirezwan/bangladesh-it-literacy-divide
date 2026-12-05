#!/usr/bin/env bash
# Build a CA bundle that also contains the intermediate certificate(s) a server forgets to send
# (bbs.gov.bd serves an incomplete chain). Verification stays ON; we only add the missing
# intermediate fetched from the certificate's own "CA Issuers" (AIA) URL.
set -euo pipefail
host="$1"; out="${2:-ca-bundle.pem}"
cp "$(python -c 'import certifi;print(certifi.where())')" "$out"
leaf=$(mktemp)
openssl s_client -connect "$host:443" -servername "$host" </dev/null 2>/dev/null | openssl x509 > "$leaf"
url=$(openssl x509 -in "$leaf" -noout -text | grep -A1 "CA Issuers" | grep -o 'http[^ ]*' | head -1 || true)
for i in 1 2 3; do
  [ -z "$url" ] && break
  echo "fetching intermediate: $url" >&2
  tmp=$(mktemp); curl -fsSL "$url" -o "$tmp"
  if openssl x509 -inform DER -in "$tmp" -out "$tmp.pem" 2>/dev/null || openssl x509 -in "$tmp" -out "$tmp.pem"; then
    cat "$tmp.pem" >> "$out"
    url=$(openssl x509 -in "$tmp.pem" -noout -text | grep -A1 "CA Issuers" | grep -o 'http[^ ]*' | head -1 || true)
  else break; fi
done
echo "$out"
