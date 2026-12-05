"""One-off helper: list document links on the BBS ICT statistics pages (run in GitHub Actions)."""
import re, sys, urllib.request, ssl
import os
ctx = ssl.create_default_context(cafile=os.environ.get("CA_BUNDLE"))
UA = {"User-Agent": "Mozilla/5.0 (research data download)"}
PAGES = [
    "https://bbs.gov.bd/pages/static-pages/6922e012933eb65569e25543",
    "http://nsds.bbs.gov.bd/en/archive/1/publications?domainsearch=2",
    "https://bbs.portal.gov.bd/site/page/b343a8b4-956b-45ca-872f-4cf9b2f1a6e0/-",
]
for url in PAGES:
    print("=" * 80, "\n", url)
    try:
        req = urllib.request.Request(url, headers=UA)
        html = urllib.request.urlopen(req, timeout=60, context=ctx).read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        print("  FAILED:", e); continue
    print("  bytes:", len(html))
    links = sorted(set(re.findall(r'(?:href|src)=["\']([^"\']+)["\']', html)))
    for l in links:
        if re.search(r'pdf|xls|csv|ict|ICT|publication|storage|upload|api', l):
            print("  LINK", l)
    for m in re.finditer(r'(https?://[^"\'\s<>]+\.(?:pdf|xlsx?|csv))', html):
        print("  URL ", m.group(1))
    if len(links) < 15:
        print("  HTML head:", html[:2500].replace("\n", " "))
