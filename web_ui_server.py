"""Serve the SecureChat UI locally with cache disabled."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
class Handler(SimpleHTTPRequestHandler):
 def end_headers(self):
  self.send_header("Cache-Control","no-store, no-cache, must-revalidate, max-age=0")
  super().end_headers()
 def do_GET(self):
  if self.path in ("/","/index.html"): self.path="/web/index.html"
  super().do_GET()
if __name__=="__main__":
 print("SecureChat web UI: http://127.0.0.1:8000")
 ThreadingHTTPServer(("127.0.0.1",8000),Handler).serve_forever()
