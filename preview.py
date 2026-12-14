"""Local preview with byte-range requests for seeking in the homepage film."""
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent / "public"


class Preview(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map,
                      ".mp4": "video/mp4", ".vtt": "text/vtt"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PUBLIC), **kwargs)

    def send_head(self):
        self.remaining = None
        src = Path(self.translate_path(self.path))
        if src.suffix != ".mp4" or not src.is_file():
            return super().send_head()
        size = src.stat().st_size
        request = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        start, end = 0, size - 1
        if request and any(request.groups()):
            left, right = request.groups()
            start = int(left) if left else max(0, size - int(right))
            if left and right:
                end = min(int(right), end)
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return None
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.remaining = end - start + 1
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(self.remaining))
        self.send_header("Content-Type", "video/mp4")
        self.end_headers()
        stream = src.open("rb")
        stream.seek(start)
        return stream

    def copyfile(self, source, outputfile):
        try:
            if self.remaining is None:
                return super().copyfile(source, outputfile)
            while self.remaining:
                part = source.read(min(65536, self.remaining))
                if not part:
                    break
                outputfile.write(part)
                self.remaining -= len(part)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass  # Normal when seeking or leaving the page.


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 4173), Preview).serve_forever()
