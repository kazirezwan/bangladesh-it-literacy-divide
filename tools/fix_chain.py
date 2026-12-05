"""Build a CA bundle that includes intermediates a server fails to send (AIA chasing).

bbs.gov.bd serves an incomplete certificate chain. Certificate verification stays ON:
we only append the issuing intermediate(s), downloaded from the URL inside the
certificate's own Authority Information Access (CA Issuers) field.
"""
import ssl, sys, urllib.request
import certifi
from cryptography import x509
from cryptography.hazmat.primitives.serialization import Encoding
from cryptography.x509.oid import AuthorityInformationAccessOID, ExtensionOID

host, out = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "ca-bundle.pem")
pem = ssl.get_server_certificate((host, 443))           # leaf only, fetched without trust
cert = x509.load_pem_x509_certificate(pem.encode())
extra = []
for _ in range(4):
    try:
        aia = cert.extensions.get_extension_for_oid(ExtensionOID.AUTHORITY_INFORMATION_ACCESS).value
    except x509.ExtensionNotFound:
        break
    urls = [d.access_location.value for d in aia if d.access_method == AuthorityInformationAccessOID.CA_ISSUERS]
    if not urls:
        break
    print("fetching intermediate:", urls[0], file=sys.stderr)
    data = urllib.request.urlopen(urls[0], timeout=30).read()
    try:
        cert = x509.load_der_x509_certificate(data)
    except ValueError:
        cert = x509.load_pem_x509_certificate(data)
    print("  got:", cert.subject.rfc4514_string(), file=sys.stderr)
    extra.append(cert.public_bytes(Encoding.PEM).decode())
    if cert.issuer == cert.subject:
        break
with open(out, "w") as f:
    f.write(open(certifi.where()).read())
    f.write("\n".join(extra))
# prove it: a fully verified handshake with the new bundle
ctx = ssl.create_default_context(cafile=out)
with ctx.wrap_socket(__import__("socket").create_connection((host, 443), timeout=30), server_hostname=host):
    print("verified TLS handshake OK with", out, file=sys.stderr)
