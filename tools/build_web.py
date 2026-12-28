"""Build the public web version into dist/ (same result as build_web.mjs, for PCs without Node).
Add --serve to also play it at http://localhost:8080"""
import functools, http.server, pathlib, re, shutil, sys, webbrowser
R = pathlib.Path(__file__).resolve().parent.parent; D = R / 'dist'
if D.exists(): shutil.rmtree(D)
shutil.copytree(R / 'game', D); shutil.copy(R / 'vendor/peerjs.min.js', D)
h = (R / 'game/index.html').read_bytes().decode('utf-8'); a = '<script type="importmap">'
if h.count(a) != 1: sys.exit('import map not found in index.html')
h = h.replace(a, '<script>window.WEB = 1</script>\n' + a)
h = h.replace('<meta name="viewport"', '<meta property="og:title" content="Nine Out: Outbreak"><meta property="og:description" content="500 zombies, one prison, up to 50 of you. Find weapons and get out.">\n<meta name="viewport"', 1)
(D / 'index.html').write_bytes(re.sub(r'<meta name="claude:search"[^>]*>\r?\n', '', h).encode('utf-8'))
(D / '_headers').write_bytes(b'/assets/*\n  Cache-Control: public, max-age=604800\n/*.js\n  Cache-Control: no-cache\n')
print('Built', D)
if '--serve' in sys.argv:
    class H(http.server.SimpleHTTPRequestHandler):
        # set here because Windows can have the wrong type for .js, which stops the game loading
        extensions_map = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.mp3': 'audio/mpeg', '': 'application/octet-stream'}
        def end_headers(self): self.send_header('Cache-Control', 'no-cache'); super().end_headers()
        def log_message(self, *a): pass
    try: s = http.server.ThreadingHTTPServer(('127.0.0.1', 8080), functools.partial(H, directory=str(D)))
    except OSError: sys.exit('Port 8080 is busy. The game may already be running: try http://localhost:8080')
    print('Nine Out is running at http://localhost:8080\nKeep this window open while you play. Close it to stop.')
    if '--no-open' not in sys.argv: webbrowser.open('http://localhost:8080')
    try: s.serve_forever()
    except KeyboardInterrupt: pass
