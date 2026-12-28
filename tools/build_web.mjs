// Build the public web version into dist/. Add --serve to also run it on http://localhost:8080
import fs from 'node:fs'; import path from 'node:path'; import http from 'node:http'; import { fileURLToPath } from 'node:url';
const R = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), D = path.join(R, 'dist');
fs.rmSync(D, { recursive: true, force: true }); fs.cpSync(path.join(R, 'game'), D, { recursive: true });
fs.copyFileSync(path.join(R, 'vendor/peerjs.min.js'), path.join(D, 'peerjs.min.js'));
let h = fs.readFileSync(path.join(R, 'game/index.html'), 'utf8'); const a = '<script type="importmap">';
if (h.split(a).length !== 2) throw new Error('import map not found in index.html');
h = h.replace(a, '<script>window.WEB = 1</script>\n' + a);
h = h.replace('<meta name="viewport"', '<meta property="og:title" content="Nine Out: Outbreak"><meta property="og:description" content="500 zombies, one prison, up to 50 of you. Find weapons and get out.">\n<meta name="viewport"');
fs.writeFileSync(path.join(D, 'index.html'), h.replace(/<meta name="claude:search"[^>]*>\r?\n/g, ''));
fs.writeFileSync(path.join(D, '_headers'), '/assets/*\n  Cache-Control: public, max-age=604800\n/*.js\n  Cache-Control: no-cache\n');
console.log('built', D);
if (process.argv.includes('--serve')) {
  const T = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.mp3': 'audio/mpeg' };
  http.createServer((q, r) => {
    let f; try { f = path.join(D, decodeURIComponent(q.url.split('?')[0])); } catch { r.writeHead(400); return r.end(); }
    if (f !== D && !f.startsWith(D + path.sep)) { r.writeHead(403); return r.end(); }
    if (f.endsWith(path.sep) || f === D) f = path.join(f, 'index.html');
    fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end('Not found'); } r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream' }); r.end(b); });
  }).listen(8080, '127.0.0.1', () => console.log('Play at http://localhost:8080  (Ctrl+C to stop)'));
}
