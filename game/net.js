// Nine Out: team mode over the page's live room. One player's game runs the guards; the rest follow it.
// Everything travels as presence (absolute state), so a lost message heals itself. Voice uses its own topic.
export const muted = new Set(), banned = new Set(); let pid = ''; try { pid = localStorage.getItem('nineout-id') || ''; if (!pid) localStorage.setItem('nineout-id', pid = Math.random().toString(36).slice(2, 12)); } catch { pid = Math.random().toString(36).slice(2, 12); } export const myPid = () => pid;
export const net = { room: null, me: null, on: false, peers: [], host: null, isHost: false, code: '', err: '' };
let base = null, t0 = 0, mine = {}, subs = [], onChange = () => { }, voiceIn = () => { };
const num = (v, a, b) => { v = +v; return Number.isFinite(v) ? Math.max(a, Math.min(b, v)) : 0; }, txt = (v, n) => String(v ?? '').replace(/[^\p{L}\p{N} .,!?'\-:()]/gu, '').slice(0, n);
export async function available() { if (base) return true; try { base = !window.claude && window.WEB ? await (await import('./webroom.js')).connect() : window.claude && window.claude.use ? await Promise.race([window.claude.use('room'), new Promise(r => setTimeout(() => r(null), 9000))]) : null; } catch { base = null; } return !!base; }
export async function join(code, info, change, voice) {
  onChange = change; voiceIn = voice || voiceIn; code = code.toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 20) || 'block-c'; net.code = code; t0 = Date.now(); mine = {};
  if (!await available()) { net.err = 'offline'; return false; }
  try { net.room = await base.join('n9-' + code); } catch (e) { net.err = e && e.code || 'failed'; return false; }
  const n = net.room.peers().filter(p => p.kind === 'viewer' && !p.sameTab).length; if (n >= 50) { leave(); net.err = 'full'; return false; }
  net.on = true; set({ pi: pid, t0, vis: !document.hidden, ...info }); subs = [net.room.onPeers(c => read(c.peers), () => { net.on = false; onChange('lost'); }), net.room.on('voice', m => { if (!m.sameTab && m.data && typeof m.data.d === 'string') voiceIn(m.peer, m.data); }, () => { })]; document.addEventListener('visibilitychange', vis); read(net.room.peers()); return true;
}
const vis = () => { if (net.on) set({ vis: !document.hidden }); };
export function set(o) { Object.assign(mine, o); if (net.room) net.room.presence(o).catch(() => { }); }
export const voiceOut = d => net.room && net.room.emit('voice', d).catch(e => { net.voiceErr = e && e.code; });
export function leave() { subs.forEach(f => f()); subs = []; document.removeEventListener('visibilitychange', vis); if (net.room) net.room.leave().catch(() => { }); banned.clear(); net.room = null; net.on = false; net.isHost = false; net.peers = []; }
function read(ps) {
  const out = []; for (const p of ps) { if (p.kind !== 'viewer') continue; const q = p.presence || {}; if (!q.t0) continue; if (!p.sameTab && banned.has(txt(q.pi, 14))) continue; if (p.sameTab) net.me = p.peer; out.push({ id: p.peer, me: p.sameTab, raw: q, name: txt(q.n, 16) || 'Inmate', role: txt(q.r, 10), t0: num(q.t0, 0, 9e15), vis: q.vis !== false, play: !!q.go, ready: !!q.go }); }
  out.sort((a, b) => a.t0 - b.t0 || (a.id < b.id ? -1 : 1)); net.peers = out.slice(0, 50); const h = net.peers.find(p => p.vis && p.play) || net.peers.find(p => p.play); net.host = h || null; net.isHost = !!h && h.me; onChange('peers');
}
export const pos = q => ({ x: num(q.x, -99, 133), z: num(q.z, -40, 52), yaw: num(q.y, -99, 99), sp: num(q.s, 0, 7), cr: num(q.c, 0, 1), h: Array.isArray(q.h) ? q.h.slice(0, 5).map(s => txt(s, 12)) : [], say: txt(q.m, 120), sayT: num(q.mt, 0, 9e15), a: Array.isArray(q.a) ? q.a.slice(-8) : [], talk: !!q.v, uni: !!q.u, zb: !!q.zb, wp: num(q.wp, 0, 3) | 0, am: !!q.am, pt: num(q.pt, -1.2, 1.2), out: !!q.ot, hid: !!q.hd, ge: ['wave', 'chin', 'scratch', 'worry', 'jacks', 'squat', 'cheer', 'hide', 'guard', 'jab', 'cross', 'hook', 'jab2', 'dance'].includes(q.ge) ? q.ge : '' });
/* 100 guards in under a kilobyte: x, z, facing, speed/state */
export function packGuards(gs) { const b = new Uint8Array(gs.length * 6); gs.forEach((g, i) => { const x = Math.round((g.p.x + 100) * 350), z = Math.round((g.p.z + 50) * 500), o = i * 6; b[o] = x & 255; b[o + 1] = x >> 8; b[o + 2] = z & 255; b[o + 3] = z >> 8; b[o + 4] = Math.round(((g.yaw + g.head) / 6.28318 % 1 + 1) % 1 * 255); b[o + 5] = (g.ko > 0 || g.up > 0 ? 15 : g.wind > 0 ? 14 : Math.min(13, Math.round(g.v * 3))) | (Math.max(0, ['patrol', 'invest', 'search', 'chase'].indexOf(g.state)) << 4) | (Math.min(3, g.see * 3 | 0) << 6); }); let s = ''; for (const v of b) s += String.fromCharCode(v); return btoa(s); }
export function unpackGuards(s) { try { const t = atob(String(s).slice(0, 1200)), o = []; for (let i = 0; i + 5 < t.length; i += 6) { const c = k => t.charCodeAt(i + k); o.push({ x: (c(0) | c(1) << 8) / 350 - 100, z: (c(2) | c(3) << 8) / 500 - 50, yaw: c(4) / 255 * 6.28318, v: (c(5) & 15) > 13 ? 0 : (c(5) & 15) / 3, ko: (c(5) & 15) === 15, hit: (c(5) & 15) === 14, state: ['patrol', 'invest', 'search', 'chase'][c(5) >> 4 & 3], see: (c(5) >> 6) / 3 }); } return o; } catch { return []; } }

/* ---------- proximity voice: Opus in small packets, played at the speaker's position ---------- */
export const voice = { on: false, state: '', ok: () => typeof AudioEncoder !== 'undefined' && !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia) };
let enc, stream, q = [], ts = 0, decs = new Map();
const b64 = u => { let s = ''; for (const v of u) s += String.fromCharCode(v); return btoa(s); }, unb = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
export async function mic() {
  if (stream) return true; if (!voice.ok()) { voice.state = 'This browser cannot send voice. Press T to type instead.'; return false; }
  try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 } }); } catch { voice.state = 'The microphone is not available. Press T to type instead.'; return false; }
  const tr = stream.getAudioTracks()[0]; tr.enabled = false; enc = new AudioEncoder({ output: c => { const u = new Uint8Array(c.byteLength); c.copyTo(u); q.push(b64(u)); if (q.length >= 6) { voiceOut({ d: q.join('|') }); q = []; } }, error() { } }); let conf = false; const feed = a => { if (voice.on) { if (!conf) { enc.configure({ codec: 'opus', sampleRate: a.sampleRate, numberOfChannels: a.numberOfChannels, bitrate: 14000 }); conf = true; } try { enc.encode(a); } catch { } } a.close(); };
  // Safari and Firefox have no track processor: read the microphone through the audio graph instead
  if (typeof MediaStreamTrackProcessor === 'undefined') { const ac = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 48000 }), s = ac.createMediaStreamSource(stream), n = ac.createScriptProcessor(2048, 1, 1), z = ac.createGain(); z.gain.value = 0; let t = 0; n.onaudioprocess = e => { const d = new Float32Array(e.inputBuffer.getChannelData(0)); feed(new AudioData({ format: 'f32-planar', sampleRate: ac.sampleRate, numberOfFrames: d.length, numberOfChannels: 1, timestamp: t, data: d })); t += d.length / ac.sampleRate * 1e6 | 0; }; s.connect(n).connect(z).connect(ac.destination); return true; }
  const rd = new MediaStreamTrackProcessor({ track: tr }).readable.getReader();
  (async () => { for (; ;) { const { value: a, done } = await rd.read(); if (done) break; feed(a); } })(); return true;
}
export async function talk(on) { if (on && !await mic()) return false; voice.on = on; if (stream) stream.getAudioTracks()[0].enabled = on; set({ v: on ? 1 : 0 }); if (!on && q.length) { voiceOut({ d: q.join('|') }); q = []; } return true; }
export function hear(peer, data, ctx, where) { // where(peer) -> {pan, gain}
  if (muted.has(peer)) return; if (!ctx || typeof AudioDecoder === 'undefined' || data.d.length > 4000) return; let d = decs.get(peer); if (!d) { const p = ctx.createPanner(); p.panningModel = 'HRTF'; p.distanceModel = 'linear'; p.refDistance = 1.5; p.maxDistance = 18; p.rolloffFactor = 1; p.connect(ctx.destination); d = { p, t: 0, n: 0 }; d.dec = new AudioDecoder({ output: a => { const b = ctx.createBuffer(1, a.numberOfFrames, a.sampleRate), f = new Float32Array(a.numberOfFrames); a.copyTo(f, { planeIndex: 0, format: 'f32-planar' }); a.close(); b.copyToChannel(f, 0); const s = ctx.createBufferSource(); s.buffer = b; s.connect(p); d.t = Math.max(d.t, ctx.currentTime + .09); if (d.t > ctx.currentTime + 1.2) return; s.start(d.t); d.t += b.duration; }, error() { decs.delete(peer); } }); d.dec.configure({ codec: 'opus', sampleRate: 48000, numberOfChannels: 1 }); decs.set(peer, d); }
  const w = where(peer); if (!w || w.d > 18) return; d.p.positionX.value = w.x; d.p.positionY.value = 1.6; d.p.positionZ.value = w.z; for (const s of data.d.split('|')) try { d.dec.decode(new EncodedAudioChunk({ type: 'key', timestamp: d.n++ * 20000, data: unb(s) })); } catch { decs.delete(peer); break; }
}
