"""PNG preview, for checking only: python -X utf8 render.py out_folder file.excalidraw ...

Uses the Edge, Chrome or Chromium that is already on the computer, without a window. Set CEREBRO_BROWSER to choose one.
"""
import base64
import http.server
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading

HERE = pathlib.Path(__file__).resolve().parent / "renderer"
PAGE = b"""<!doctype html><meta charset=utf8><script>window.EXCALIDRAW_ASSET_PATH='/'</script><script src=b.js></script><script>
const send = (path, body) => fetch(path, {method: 'POST', body});
const small = async png => { const i = new Image(); i.src = png; await i.decode(); const c = document.createElement('canvas');
  c.width = i.width; c.height = i.height; c.getContext('2d').drawImage(i, 0, 0); return c.toDataURL('image/webp', 0.85); };
(async () => {
  while (!window.ready) await new Promise(r => setTimeout(r, 50));
  for (let i = 0; i < %d; i++) {
    try { const png = await render(await (await fetch('/drawing/' + i)).json(), %s); if (%s) await send('/small/' + i, await small(png)); await send('/done/' + i, png); }
    catch (e) { await send('/failed/' + i, String(e)); }
  }
})();
</script>"""


def browser():
    """The path of a browser that can draw, or None."""
    if own := os.environ.get("CEREBRO_BROWSER"):
        return shutil.which(own) or (own if os.path.isfile(own) else None)
    for base in filter(None, map(os.environ.get, ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA"))):
        for p in (r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"):
            if os.path.isfile(os.path.join(base, p)):
                return os.path.join(base, p)
    for app in ("Google Chrome", "Microsoft Edge", "Chromium"):
        if os.path.isfile(p := f"/Applications/{app}.app/Contents/MacOS/{app}"):
            return p
    names = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "microsoft-edge-stable")
    return next(filter(None, map(shutil.which, names)), None)


def render(out, files, seconds=60, scale=1, share=False):
    """Writes one PNG per drawing, and to share also a WebP, which is far smaller. Returns what went wrong."""
    program = browser()
    if not program:
        return ["no Edge, Chrome or Chromium found. Install one, or set CEREBRO_BROWSER to its path"]
    drawings = [pathlib.Path(f).read_bytes() for f in files]
    left, wrong, finished = set(range(len(files))), [], threading.Event()

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a):
            super().__init__(*a, directory=str(HERE))

        def log_message(self, *a):
            pass

        def reply(self, body, kind):
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/run":
                self.reply(PAGE % (len(files), str(scale).encode(), str(int(share)).encode()), "text/html; charset=utf-8")
            elif self.path.startswith("/drawing/"):
                self.reply(drawings[int(self.path.rsplit("/", 1)[1])], "application/json")
            else:
                super().do_GET()

        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"]))
            _, what, i = self.path.split("/")
            if what == "small":
                (pathlib.Path(out) / (pathlib.Path(files[int(i)]).stem + ".webp")).write_bytes(base64.b64decode(body.split(b",", 1)[1]))
                return self.reply(b"", "text/plain")
            if what == "done":
                png = pathlib.Path(out) / (pathlib.Path(files[int(i)]).stem + ".png")
                png.write_bytes(base64.b64decode(body.split(b",", 1)[1]))
                if not share:
                    print(png)
            else:
                wrong.append(f"{files[int(i)]}: {body.decode('utf-8', 'replace')}")
            self.reply(b"", "text/plain")
            left.discard(int(i))
            if not left:
                finished.set()

    os.makedirs(out, exist_ok=True)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        args = [program, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check", "--disable-extensions", f"--user-data-dir={profile}"]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            args.append("--no-sandbox")  # Chrome refuses to start as root without it, for example in a container
        run = subprocess.Popen([*args, f"http://127.0.0.1:{server.server_port}/run"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not finished.wait(seconds):
            wrong += [f"{files[i]}: no picture after {seconds} seconds" for i in sorted(left)]
        run.terminate()
        try:
            run.wait(10)
        except subprocess.TimeoutExpired:
            run.kill()
    server.shutdown()
    return wrong


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    if problems := render(sys.argv[1], sys.argv[2:]):
        sys.exit("NO PREVIEW:\n" + "\n".join(f"- {p}" for p in problems))
