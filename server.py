"""
Interview Copilot — Local HTTPS Server
Phone pe Chrome mein kholo: https://192.168.X.X:8443
(Pehli baar certificate warning aayegi — Advanced > Proceed dabao)
"""
import http.server, ssl, socketserver, os, socket, sys, tempfile

PORT = 8443
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ── Self-signed certificate generate karo ──────────────────────────────────────
def make_cert():
    try:
        from cryptography import x509
        from cryptography.x509.oid import NameOID
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        import datetime

        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, u"Interview Copilot")])
        cert = (
            x509.CertificateBuilder()
            .subject_name(name).issuer_name(name)
            .public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(datetime.datetime.utcnow())
            .not_valid_after(datetime.datetime.utcnow() + datetime.timedelta(days=365))
            .sign(key, hashes.SHA256())
        )
        cf = tempfile.NamedTemporaryFile(suffix='.crt', delete=False)
        kf = tempfile.NamedTemporaryFile(suffix='.key', delete=False)
        cf.write(cert.public_bytes(serialization.Encoding.PEM));  cf.close()
        kf.write(key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.TraditionalOpenSSL,
            serialization.NoEncryption()
        ));  kf.close()
        return cf.name, kf.name
    except ImportError:
        print("\n[ERROR] cryptography package nahi mila.")
        print("        Run karo: pip install cryptography")
        sys.exit(1)

# ── Handler ────────────────────────────────────────────────────────────────────
class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache, no-store')
        self.send_header('Access-Control-Allow-Origin', '*')
        super().end_headers()
    def log_message(self, fmt, *args):
        pass  # quiet

# ── Main ───────────────────────────────────────────────────────────────────────
cert_file, key_file = make_cert()

ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain(cert_file, key_file)

# Local IP dhundho
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    LOCAL_IP = s.getsockname()[0]
    s.close()
except:
    LOCAL_IP = "127.0.0.1"

with socketserver.TCPServer(("0.0.0.0", PORT), Handler) as httpd:
    httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
    print("=" * 50)
    print("  INTERVIEW COPILOT SERVER")
    print("=" * 50)
    print(f"\n  Phone Chrome mein yeh kholo:")
    print(f"\n  https://{LOCAL_IP}:{PORT}")
    print(f"\n  Certificate warning aaye to:")
    print(f"  Advanced > Proceed to {LOCAL_IP} (unsafe)")
    print(f"\n  Ctrl+C se band karo")
    print("=" * 50)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  Server band hua.")
    finally:
        os.unlink(cert_file)
        os.unlink(key_file)
