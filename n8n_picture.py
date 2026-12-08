"""Small local PNG renderer for the n8n forms. Run with python n8n_picture.py."""
import hashlib
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

from artwork import COLOURS, render, validate_drawing

ROOT = Path(__file__).resolve().parent
SCENES = ("box", "basket", "plate", "booklet", "plate and booklet", "ring", "chocolates", "bracelet", "ring and bracelet")

PICTURES = ROOT / "local" / "n8n-pictures"


class PictureHandler(BaseHTTPRequestHandler):
    def send(self, code, kind, data):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/picture":
            return self.send_error(404)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if self.headers.get_content_type() != "application/json" or not 0 < size <= 65536:
                raise ValueError("Send a small JSON picture brief.")
            brief = json.loads(self.rfile.read(size))
            idea = brief["idea"]
            if not isinstance(idea, str) or not 1 <= len(idea.strip()) <= 1200:
                raise ValueError("Enter a gift idea of up to 1200 characters.")
            if brief["scene"] not in SCENES or brief["palette"] not in COLOURS:
                raise ValueError("Unknown gift or colour palette.")
            for layer in brief["motif"]:
                if isinstance(layer, dict) and re.fullmatch(r"[0-9a-fA-F]{6}", str(layer.get("color"))):
                    layer["color"] = "#" + layer["color"]
            validate_drawing(brief["motif"])
            png = render(idea, brief)
        except (KeyError, TypeError, ValueError) as exc:
            return self.send(400, "text/plain; charset=utf-8", str(exc).encode())
        name = hashlib.sha256(png).hexdigest() + ".png"
        # Only return the link once the complete image is on disk.
        with NamedTemporaryFile(dir=PICTURES, delete=False) as temp:
            temp.write(png)
        Path(temp.name).replace(PICTURES / name)
        body = json.dumps({"picture": f"http://127.0.0.1:8788/pictures/{name}"}).encode()
        self.send(200, "application/json", body)

    def do_GET(self):
        match = re.fullmatch(r"/pictures/([0-9a-f]{64}\.png)", urlsplit(self.path).path)
        if not match or not (PICTURES / match[1]).is_file():
            return self.send_error(404)
        self.send(200, "image/png", (PICTURES / match[1]).read_bytes())


if __name__ == "__main__":
    PICTURES.mkdir(parents=True, exist_ok=True)
    print("n8n picture helper on http://127.0.0.1:8788", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8788), PictureHandler).serve_forever()
