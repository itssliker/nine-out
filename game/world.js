// Nine Out: the prison. Metres. x = east, z = south, y = up.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { buildWing } from './wing.js'; import { buildWash } from './wash.js'; import { buildDetail } from './detail.js'; import { buildAnnex, HIDE, insideAnnex } from './annex.js';

/* ---------- procedural textures ---------- */
function rng(seed) { let s = seed >>> 0; return () => ((s = Math.imul(s ^ (s >>> 15), 2246822519) + 0x6D2B79F5 | 0, (s ^ (s >>> 13)) >>> 0) / 4294967296); }
function noiseField(size, seed, octaves = 5, base = 4, gain = .55) {
  const out = new Float32Array(size * size), r = rng(seed);
  let amp = 1, tot = 0;
  for (let o = 0, f = base; o < octaves; o++, f *= 2) {
    const g = new Float32Array(f * f).map(() => r());
    for (let y = 0; y < size; y++) {
      const fy = y / size * f, y0 = fy | 0, ty = fy - y0, sy = ty * ty * (3 - 2 * ty), a = y0 * f, b = ((y0 + 1) % f) * f;
      for (let x = 0; x < size; x++) {
        const fx = x / size * f, x0 = fx | 0, tx = fx - x0, sx = tx * tx * (3 - 2 * tx), x1 = (x0 + 1) % f;
        const p = g[a + x0] + (g[a + x1] - g[a + x0]) * sx, q = g[b + x0] + (g[b + x1] - g[b + x0]) * sx;
        out[y * size + x] += (p + (q - p) * sy) * amp;
      }
    }
    tot += amp; amp *= gain;
  }
  for (let i = 0; i < out.length; i++) out[i] /= tot;
  return out;
}
function tex(canvas, srgb, rep = 1) {
  const t = new THREE.CanvasTexture(canvas);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
const cv = (w, h = w) => Object.assign(document.createElement('canvas'), { width: w, height: h });
// px(i, x, y) returns [r,g,b, height 0..1, rough 0..1]
function surface(size, px, strength, rep) {
  const c = cv(size), n = cv(size), r = cv(size), cx = c.getContext('2d'), nx = n.getContext('2d'), rx = r.getContext('2d');
  const C = cx.createImageData(size, size), N = nx.createImageData(size, size), R = rx.createImageData(size, size), H = new Float32Array(size * size);
  for (let y = 0, i = 0; y < size; y++) for (let x = 0; x < size; x++, i++) {
    const p = px(i, x, y), k = i * 4;
    C.data[k] = p[0]; C.data[k + 1] = p[1]; C.data[k + 2] = p[2]; C.data[k + 3] = 255;
    H[i] = p[3]; R.data[k] = R.data[k + 1] = R.data[k + 2] = p[4] * 255; R.data[k + 3] = 255;
  }
  for (let y = 0, i = 0; y < size; y++) for (let x = 0; x < size; x++, i++) {
    const l = H[y * size + (x + size - 1) % size], ri = H[y * size + (x + 1) % size], u = H[((y + size - 1) % size) * size + x], d = H[((y + 1) % size) * size + x];
    let a = (l - ri) * strength, b = (d - u) * strength; const q = 1 / Math.hypot(a, b, 1), k = i * 4;
    N.data[k] = (a * q * .5 + .5) * 255; N.data[k + 1] = (b * q * .5 + .5) * 255; N.data[k + 2] = (q * .5 + .5) * 255; N.data[k + 3] = 255;
  }
  cx.putImageData(C, 0, 0); nx.putImageData(N, 0, 0); rx.putImageData(R, 0, 0);
  return { map: tex(c, true, rep), normalMap: tex(n, false, rep), roughnessMap: tex(r, false, rep) };
}
export const M = {}; const LT = {}; export const reflect = { map: { value: null }, mat: { value: new THREE.Matrix4() }, on: { value: 0 } }; export const wetness = { value: 0 }; export const rot = { value: 0 };
export async function loadSurfaces(b) { const L = new THREE.TextureLoader(); await Promise.all(['wall', 'rough', 'paint', 'floor', 'ground'].flatMap(n => ['_c', '_n', '_r'].map(async k => { const t = LT[n + k] = await L.loadAsync(b + 'w_' + n + k + '.jpg'); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; if (k === '_c') t.colorSpace = THREE.SRGBColorSpace; }))); }
function macro(m, n) {
  const floor = n === 'floor', up = ['wall', 'rough', 'paint'].includes(n);
  m.onBeforeCompile = s => {
    s.uniforms.rfl = reflect.map; s.uniforms.rfm = reflect.mat; s.uniforms.rfo = reflect.on; s.uniforms.wetU = wetness; s.uniforms.rotU = rot;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; varying vec4 vR; uniform mat4 rfm;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.)).xyz; vR = rfm * vec4(vW, 1.);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; varying vec4 vR; uniform sampler2D rfl; uniform float rfo, wetU, rotU; float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);} float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y);} float mac;')
      .replace('#include <map_fragment>', '#include <map_fragment>\n' + (up ? 'float q = vW.x + vW.z * 1.3; mac = n2(vec2(q * .17, vW.y * .3)) * .6 + n2(vec2(q * .6, vW.y * .9) + 7.) * .4; diffuseColor.rgb *= .74 + .5 * mac; float dirt = exp(-fract(vW.y / 4.) * 4. / .35) * step(vW.y, 4.) * (.35 + .65 * n2(vec2(q * 2.3, vW.y * 3.))); diffuseColor.rgb *= 1. - .5 * dirt; if (rotU > .01) { float mo = n2(vec2(q * .55, vW.y * .8)) * .55 + n2(vec2(q * 2.6, vW.y * 2.9)) * .3 + n2(vec2(q * 9., vW.y * 11.)) * .15, st = n2(vec2(q * 5.5, vW.y * .22 + 3.)); float m1 = smoothstep(.52, .70, mo + .16 * smoothstep(1.4, .0, vW.y)); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.34, .43, .27), rotU * m1 * .85); diffuseColor.rgb *= 1. - rotU * .45 * smoothstep(.55, .8, st) * smoothstep(.2, 3.4, vW.y); float bz = n2(vec2(q * .42 + 31., 4.)), b2 = n2(vec2(q * 6., vW.y * 7.)) * .6 + n2(vec2(q * 17., vW.y * 15.)) * .4; float bl = smoothstep(.70, .78, bz) * smoothstep(1.9, 1.2, vW.y) * smoothstep(.2, .7, vW.y) * smoothstep(.46, .6, b2); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.032, .004, .003), rotU * bl * .92); }' : 'mac = n2(vW.xz * .13) * .6 + n2(vW.xz * .5 + 9.) * .4; diffuseColor.rgb *= .72 + .54 * mac; float rb = 0.; if (rotU > .01) { float a1 = n2(vW.xz * .34 + 17.), a2 = n2(vW.xz * 2.3) * .6 + n2(vW.xz * 7.7) * .4; rb = rotU * smoothstep(.70, .76, a1 * .72 + a2 * .3); float gr = n2(vW.xz * 1.1 + 4.) * .6 + n2(vW.xz * 5.2) * .4; diffuseColor.rgb *= 1. - .34 * rotU * smoothstep(.4, .75, gr); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.024, .003, .002), rb * .92); }' + (n === 'ground' ? ' float pud = wetU * smoothstep(.42, .62, n2(vW.xz * .32 + 3.)); diffuseColor.rgb *= 1. - .42 * wetU - .2 * pud;' : '')))
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + (floor ? 'roughnessFactor = clamp(roughnessFactor * (.62 + .8 * mac), .16, 1.); roughnessFactor = mix(roughnessFactor, .2, rb);' : n === 'ground' ? 'roughnessFactor = mix(roughnessFactor, .55, wetU); roughnessFactor = mix(roughnessFactor, .06, pud);' : ''));
    if (floor) s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'if (rfo > .01) { vec2 ru = vR.xy / vR.w + normal.xz * .0; vec3 vn = normalize(vViewPosition); float fz = pow(1. - clamp(dot(vn, normal), 0., 1.), 3.); float rg = roughnessFactor; float bl = .0015 + rg * rg * .028; vec3 rc = vec3(0.); float a0 = h2(gl_FragCoord.xy) * 6.283; for (int i = 0; i < 9; i++) { float a = a0 + float(i) * 2.4, l = sqrt((float(i) + .5) / 9.) * bl; rc += min(texture2D(rfl, ru + vec2(cos(a), sin(a) * 2.2) * l).rgb, vec3(6.)); } outgoingLight += rc / 9. * (.035 + .62 * fz) * (1. - smoothstep(.35, .95, rg)) * rfo; }\n#include <opaque_fragment>');
  }; m.customProgramCacheKey = () => 'macro' + n; return m;
}
export function makeMaterials() {
  const S = 512, big = noiseField(S, 3, 4, 3), fine = noiseField(S, 9, 5, 32, .7), mid = noiseField(S, 21, 5, 8), spots = noiseField(S, 33, 3, 48);
  const crack = i => { const v = Math.abs(mid[i] - .5); return v < .0035 && big[i] > .6 ? 1 : 0; };
  const conc = (tr, tg, tb, lo, hi, pit, r0, r1) => (i, x, y) => {
    const v = lo + (hi - lo) * (big[i] * .55 + mid[i] * .3 + fine[i] * .15), hole = spots[i] > pit ? 1 : 0, ck = crack(i), stain = Math.max(0, big[(i * 1 + 90 * S) % (S * S)] - .56) * 1.5;
    const k = v * (1 - hole * .3) * (1 - ck * .5) * (1 - stain * .5);
    return [k * tr, k * tg, k * tb, mid[i] * .4 + fine[i] * .5 - hole * .5 - ck * .6, r0 + (r1 - r0) * mid[i]];
  };
  const std = (o) => new THREE.MeshStandardMaterial(o);
  // baked surfaces, with slow variation across the building so nothing visibly repeats
  const big3 = (n, rep, ns, o = {}) => { const g = k => { const t = LT[n + k]; t.repeat.set(rep, rep); return t; }; return macro(std({ map: g('_c'), normalMap: g('_n'), roughnessMap: g('_r'), normalScale: new THREE.Vector2(ns, ns), ...o }), n); };
  M.wall = big3('wall', .3333, .9); M.rough = big3('rough', .4, 1.2); M.paint = big3('paint', .3, .8); M.floor = big3('floor', .25, .55); M.ground = big3('ground', .3, 1);
  const tile = surface(S, (i, x, y) => { const j = (x % 64 < 3 || y % 64 < 3) ? 1 : 0, v = (190 + 40 * big[i]) * (1 - j * .45); return [v, v * .99, v * .93, j ? 0 : .6, j ? .9 : .2 + mid[i] * .2]; }, 3, .5);
  M.tile = std({ ...tile });
  const mt = surface(256, (i, x, y) => { const v = 190 + 50 * fine[(y * S + (x >> 4)) % (S * S)]; return [v, v, v, .5 + .1 * fine[(y * S + (x >> 5)) % (S * S)], .3 + .35 * mid[(y * 2 * S + x * 2) % (S * S)]]; }, 1, 1);
  M.steel = std({ ...mt, color: 0x9aa0a2, metalness: .85 });
  M.bars = std({ roughnessMap: mt.roughnessMap, color: 0x3d4442, metalness: .55, roughness: .9 });
  M.dark = std({ color: 0x1b1d1d, roughness: .7, metalness: .3 });
  M.rust = std({ ...surface(256, (i, x, y) => { const q = mid[(y * 2 * S + x * 2) % (S * S)], f = fine[(y * S + x) % (S * S)]; return q > .5 ? [118 + 50 * f, 62 + 30 * f, 34, f, .95] : [104, 108, 104, .4, .6]; }, 2.5, 1), metalness: .35 });
  M.blanket = std({ color: 0x5c5f58, roughness: 1, normalMap: M.ground.normalMap });
  M.sheet = std({ color: 0xb9b4a6, roughness: 1, normalMap: M.ground.normalMap });
  M.wood = std({ color: 0x6e4c30, roughness: .75, normalMap: mt.normalMap });
  M.red = std({ color: 0x9c2b1f, roughness: .55, metalness: .1 });
  M.white = std({ color: 0xd9d8d2, roughness: .45 });
  M.truck = std({ color: 0x39566b, roughness: .4, metalness: .35 });
  M.canvas = std({ color: 0x75705c, roughness: 1, normalMap: M.ground.normalMap });
  M.line = std({ color: 0xc9b23c, roughness: .8 });
  M.glass = std({ color: 0xa9c4cc, roughness: .2, emissive: 0x9fc0d0, emissiveIntensity: 1 });
  M.lamp = std({ color: 0xffffff, emissive: 0xffe2b0, emissiveIntensity: 3 });
  M.dirt = std({ ...surface(256, (i, x, y) => { const f = fine[y * S + x], v = 50 + 90 * f; return [v * 1.1, v * .9, v * .7, f, 1]; }, 6, 1) });
  // chain link
  const f = cv(128), g = f.getContext('2d'); g.strokeStyle = '#cfd4d4'; g.lineWidth = 7;
  g.beginPath(); for (const o of [-128, 0, 128]) { g.moveTo(o, 0); g.lineTo(o + 128, 128); g.moveTo(o + 128, 0); g.lineTo(o, 128); } g.stroke();
  const ft = tex(f, true, 5); M.fence = std({ map: ft, alphaTest: .35, transparent: false, side: THREE.DoubleSide, metalness: .6, roughness: .5, color: 0x9aa09e });
}

/* ---------- geometry batching ---------- */
const batch = {};
export const solids = []; // {x0,x1,y0,y1,z0,z1,door?}
function put(mat, g) { (batch[mat] ||= []).push(g.index ? g.toNonIndexed() : g); return g; }
function worldUV(g) {
  const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv;
  for (let i = 0; i < p.count; i++) {
    const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
    if (ay > ax && ay > az) u.setXY(i, p.getX(i), p.getZ(i)); else if (ax > az) u.setXY(i, p.getZ(i), p.getY(i)); else u.setXY(i, p.getX(i), p.getY(i));
  }
  return g;
}
export function box(mat, x0, x1, y0, y1, z0, z1, solid = true) {
  const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  put(mat, worldUV(g)); if (solid) solids.push({ x0, x1, y0, y1, z0, z1 });
}
function cyl(mat, x, y, z, r, h, axis = 'y', seg = 10, r2 = r) {
  const g = new THREE.CylinderGeometry(r2, r, h, seg); if (axis === 'x') g.rotateZ(Math.PI / 2); if (axis === 'z') g.rotateX(Math.PI / 2);
  g.translate(x, y, z); put(mat, g);
}
// wall with a painted lower band both sides
function wall(x0, x1, z0, z1, h, band = true, y0 = 0) {
  box('wall', x0, x1, y0, h, z0, z1);
  if (band) { box('paint', x0 - .012, x1 + .012, .14, 1.35, z0 - .012, z1 + .012, false); box('dark', x0 - .02, x1 + .02, 0, .14, z0 - .02, z1 + .02, false); }
}

export const CELLS = []; export const doors = {}; export const lamps = []; export const spots = {};
export let scene;
export function buildWorld(sc) {
  scene = sc;
  const H = 9, T = .3;
  /* floors, roofs */
  box('floor', -22, 22, -.2, 0, -14, 7, false); box('tile', -22, 0, -.2, .002, 7, 19, false); box('floor', 0, 22, -.2, .001, 7, 17, false);
  box('ground', 0, 22, -.2, -.001, 17, 32, false); box('ground', -22, 0, -.2, -.001, 19, 32, false); box('ground', 22, 70, -.2, -.001, -26, 32, false); box('ground', -100, 134, -.4, -.05, -60, 60, false);
  box('wall', -22, 22, H, H + .4, -14.3, 7.3); box('wall', -22, 22, 4, 4.3, 7.3, 17.3); box('wall', -22, 0, 4, 4.3, 17.3, 19.3);
  /* hall shell */
  wall(-22.3, -22, -14.3, -1.5, H); wall(-22.3, -22, 1.5, 19.3, H); box('wall', -22.3, -22, 2.9, H, -1.5, 1.5);
  // south wall with canteen opening and back-room door
  wall(-22, -15, 7, 7.3, 4.6); wall(-11, 12, 7, 7.3, 4.6); wall(13.6, 22, 7, 7.3, 4.6);
  box('wall', -15, -11, 2.9, 4.6, 7, 7.3); box('wall', 12, 13.6, 2.35, 4.6, 7, 7.3);
  for (let x = -22; x < 22; x += 4) { box('wall', x, x + .9, 4.6, 8.2, 7, 7.3); // clerestory piers
    for (let k = 1; k < 4; k++) cyl('bars', x + .9 + k * .77, 6.4, 7.15, .035, 3.6); box('bars', x + .9, x + 4, 6.36, 6.42, 7.1, 7.2, false); }
  box('wall', -22, 22, 8.2, H, 7, 7.3);
  // east wall with yard door + passage door
  wall(22, 22.3, -14.3, -13.2, H); wall(22, 22.3, -11.8, 2, H); wall(22, 22.3, 5.2, 17.3, H);
  box('wall', 22, 22.3, 2.9, H, 2, 5.2); box('wall', 22, 22.3, 2.3, H, -13.2, -11.8);
  /* cells: 10 on the ground, 10 above */
  wall(-22, 22, -14.3, -14, H, false);
  for (const y of [0, 4]) {
    box('rough', -22, 22, y, y + 4 - (y ? 0 : .25), -11.3, -11); // back wall of cells
    for (let i = 0; i <= 10; i++) { const x = -20 + i * 4; box('wall', x - .15, x + .15, y, y + 3.75, -11, -7); box('paint', x - .162, x + .162, y + .1, y + 1.35, -10.99, -7.01, false); }
    for (let i = 0; i < 10; i++) cell(-20 + i * 4, y, i);
  }
  box('wall', -22, 22, 3.75, 4, -11, -5.2); box('wall', -22, 22, 7.75, 8, -11, -6.8); box('dark', -22, 22, 3.7, 3.76, -5.3, -5.15, false);
  wall(-22, -20.15, -7.3, -7, 9); wall(20.15, 22, -7.3, -7, 9);
  // walkway rail + mesh + posts
  for (let x = -21.8; x < 22; x += 2) { cyl('bars', x, 4.55, -5.25, .025, 1.1); }
  for (const y of [4.3, 4.7, 5.1]) cyl('bars', 0, y, -5.25, .022, 44, 'x');
  for (let x = -20; x <= 20; x += 8) { box('bars', x - .1, x + .1, 0, 3.75, -5.45, -5.25); }
  // stairs
  for (let i = 0; i < 14; i++) box('steel', 20.4 - i * .0, 21.8, i * .28, i * .28 + .05, 1 - i * .43, 1.45 - i * .43, false);
  solids.push({ x0: 20.3, x1: 22, y0: 0, y1: 4, z0: -5, z1: 1.5 }); for (const x of [20.35, 21.85]) { const g = new THREE.BoxGeometry(.06, .25, 7.4); g.rotateX(.578); g.translate(x, 1.9, -1.7); put('bars', g); }
  /* hall furniture */
  for (const [x, z] of [[-14, 1.6], [-7.5, 1.6], [-1, 1.6], [5.5, 1.6]]) table(x, z);
  box('dark', 15.2, 18.6, 0, 1.05, 3.2, 3.5); box('dark', 15.2, 15.5, 0, 1.05, 3.5, 5.6); box('steel', 15.1, 18.7, 1.05, 1.1, 3.1, 3.6, false); box('steel', 15.1, 15.6, 1.05, 1.1, 3.6, 5.7, false); // guard desk
  box('white', 16.6, 17.2, 1.1, 1.5, 3.25, 3.35, false); box('glass', 16.64, 17.16, 1.14, 1.46, 3.35, 3.36, false);
  for (let x = -20; x < 22; x += 8) { box('bars', x + 3.5, x + 4.5, 7.2, 7.3, -1.2, 1.2, false); box('lamp', x + 3.56, x + 4.44, 7.17, 7.2, -1.1, 1.1, false); cyl('bars', x + 4, 8.1, 0, .02, 1.7); lamps.push([x + 4, 7, 0]); }
  cyl('rust', 0, 8.3, 5.6, .14, 44, 'x'); cyl('steel', 0, 8.1, 5.1, .08, 44, 'x'); cyl('rust', 0, 3.5, -4.9, .05, 44, 'x');
  box('line', -22, 22, .002, .006, -4.72, -4.62, false);
  /* canteen */
  wall(-.3, 0, 7.3, 19.3, 4, false); wall(-22, 0, 19, 19.3, 4); box('tile', -22, -.3, 0, 1.6, 18.96, 19, false);
  for (const [x, z] of [[-18, 11], [-13, 11], [-8, 11], [-18, 14.6], [-13, 14.6], [-8, 14.6]]) table(x, z);
  box('steel', -4.4, -3.5, 0, .95, 8.6, 17); for (let z = 9.2; z < 16.5; z += 1.2) { box('dark', -4.25, -3.65, .95, .99, z, z + .9, false); } box('steel', -4.5, -3.4, 1.7, 1.75, 8.6, 17, false); for (const z of [8.7, 12.8, 16.9]) cyl('steel', -3.95, 1.35, z, .025, .8);
  box('steel', -1.5, -.35, 0, .9, 9, 13.5); box('dark', -1.4, -.4, .9, .95, 9.2, 11, false); box('steel', -1.5, -.35, 0, 2.1, 14, 16.5); box('steel', -1.7, -.35, 2.3, 2.9, 9, 11.2, false);
  for (const [x, z] of [[-18, 13], [-9, 13]]) { box('lamp', x - .7, x + .7, 3.94, 3.98, z - .15, z + .15, false); lamps.push([x, 3.7, z]); }
  /* back room: laundry + stores */
  wall(5.7, 6, 7.3, 17.3, 4); wall(6, 11, 17, 17.3, 4); wall(15, 22, 17, 17.3, 4); box('wall', 11, 15, 3, 4, 17, 17.3); wall(0, 5.7, 17, 17.3, 4, false);
  for (let x = 16; x < 21.5; x += 1.45) { box('white', x, x + 1.3, 0, 1.35, 15.5, 16.8); const g = new THREE.TorusGeometry(.36, .06, 8, 24); g.translate(x + .65, .75, 15.48); put('steel', g); cyl('dark', x + .65, .75, 15.49, .33, .02, 'z', 24); box('dark', x + .1, x + 1.2, 1.15, 1.28, 15.47, 15.5, false); }
  for (const [x, z] of [[6.1, 8], [6.1, 11.4]]) { for (const y of [.15, .85, 1.55, 2.25]) box('steel', x, x + .7, y, y + .04, z, z + 2.8, false); solids.push({ x0: x, x1: x + .7, y0: 0, y1: 2.3, z0: z, z1: z + 2.8 }); for (const a of [0, .7]) for (const b of [0, 2.8]) cyl('steel', x + a, 1.15, z + b, .025, 2.3); for (let k = 0; k < 9; k++) box(k % 3 ? 'sheet' : 'blanket', x + .08, x + .62, .19 + (k % 3) * .7, .5 + (k % 3) * .7, z + .15 + (k / 3 | 0) * .9, z + .85 + (k / 3 | 0) * .9, false); }
  for (const [x, z] of [[10, 10.2], [17.2, 10.6], [18.9, 12.4]]) cart(x, z);
  box('lamp', 13, 14.4, 3.94, 3.98, 11.8, 12.1, false); lamps.push([13.7, 3.6, 12]);
  cyl('rust', 14, 3.7, 8, .1, 16, 'x'); cyl('steel', 14, 3.55, 8.4, .06, 16, 'x');
  /* loading dock + truck */
  wall(0, .3, 17.3, 32, 5, false); wall(0, 22.3, 32, 32.3, 5, false); wall(22, 22.3, 17.3, 32, 5, false); // enclosed yard; truck gate drawn on the south wall
  box('bars', 10, 16, 0, 4.2, 31.9, 32, false); for (let x = 10; x <= 16; x += .4) cyl('steel', x, 2.1, 31.86, .03, 4.2);
  truck(13, 23.5); box('lamp', 12.6, 13.4, 3.4, 3.5, 17.35, 17.5, false); lamps.push([13, 3.3, 18.6]);
  for (const [x, z] of [[3, 19], [4.3, 19.2], [3.4, 20.4], [19, 19]]) box('wood', x, x + 1.1, 0, 1.1, z, z + 1.1); box('wood', 3.5, 4.5, 1.1, 2, 19.3, 20.3);
  /* service passage */
  for (const [y, r, m] of [[2.9, .13, 'rust'], [2.5, .08, 'steel'], [2.2, .06, 'rust']]) cyl(m, 0, y, -13.78, r, 44, 'x');
  for (const x of [-14, -2, 8, 16]) { box('rust', x, x + .9, 0, 1.4, -13.98, -13.45); lamps.push([x + 3, 3, -12.6]); box('lamp', x + 2.9, x + 3.1, 3.1, 3.25, -12.8, -12.5, false); }
  box('wall', -22, 22, 3.5, 3.75, -14, -11.3);
  yard();
  // painted lettering
  const sign = (t, w, h, x, y, z, ry, col = '#d9d4c4') => { const c = cv(512, 512 * h / w | 0), g = c.getContext('2d'); g.fillStyle = col; g.font = `700 ${c.height * .82}px "Saira Stencil One", Impact, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, 256, c.height * .54, 500); g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 900; i++) { g.globalAlpha = Math.random() * .5; g.beginPath(); g.arc(Math.random() * 512, Math.random() * c.height, Math.random() * 5, 0, 7); g.fill(); } const T = tex(c, true); const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: T, transparent: true, roughness: .8, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false })); m.position.set(x, y, z); m.rotation.y = ry; m.receiveShadow = true; sc.add(m); };
  for (let i = 0; i < 10; i++) { sign('C' + (i + 1), .5, .28, -18 + i * 4, 3.86, -5.19, 0); sign('C' + (i + 11), .5, .28, -18 + i * 4, 7.87, -6.79, 0); }
  sign('BLOCK C', 5.2, 1.3, -21.98, 6.2, 0, Math.PI / 2, '#8f2f22'); for (const [t, x, z] of [['SECURITY', -62, -1.78], ['WORKSHOP', -46, -1.78], ['INFIRMARY', -30, -1.78], ['GARAGE', -62, 1.78], ['BOILER', -46, 1.78], ['LIBRARY', -30, 1.78]]) sign(t, 1.5, .3, x, 2.62, z, z < 0 ? 0 : Math.PI); sign('BLOCK D', 3.6, .8, -46, 3.7, 23.97, Math.PI, '#8f2f22'); sign('STORES', 1.6, .34, -31.22, 2.9, 30.4, -Math.PI / 2); for (let i = 0; i < 8; i++) sign('D' + (i + 1), .5, .28, -66 + i * 4, 4.5, 41.18, Math.PI); sign('CANTEEN', 1.9, .4, -13, 3.2, 6.985, Math.PI); sign('STAFF ONLY', 1.3, .26, 12.8, 2.62, 6.985, Math.PI, '#8f2f22'); sign('YARD', 1.6, .42, 21.985, 3.25, 3.6, -Math.PI / 2); sign('4', 2.4, 3, 21.9 + .42, 5.5, 9, Math.PI / 2, '#5a5a55');
  buildWing({ box, cyl, wall, door, lamps, table, solids, truck, cellDoor });
  buildAnnex({ box, cyl, wall, door, lamps, table, solids, sign }); buildWash({ box, cyl, wall, door, lamps, solids }); sign('WASHROOM', 1.7, .34, 26, 2.68, 8.485, Math.PI);
  buildDetail({ box, cyl, table, scene: sc, SOLID: (x0, x1, y0, y1, z0, z1) => solids.push({ x0, x1, y0, y1, z0, z1 }) });
  /* moving parts */
  door('yard', 22.15, 3.6, 3.1, 'x', 2.85); door('pass', 22.15, -12.5, 1.36, 'x', 2.3); door('back', 12.8, 7.15, 1.56, 'z', 2.35);
  for (const k in batch) { const list = batch[k].map(g => { const o = new THREE.BufferGeometry(); for (const a of ['position', 'normal', 'uv']) o.setAttribute(a, g.attributes[a]); return o; }); const m = new THREE.Mesh(mergeGeometries(list), M[k]); m.castShadow = !['lamp', 'glass', 'line'].includes(k); m.receiveShadow = true; m.name = k; sc.add(m); delete batch[k]; }
}
function cell(x, y, i) {
    if (!y) CELLS.push({ i, x0: x + .15, x1: x + 3.85, cx: x + 2 });
  // bunk on the left wall
  for (const by of [.5, 1.7]) { box('bars', x + .15, x + 1.05, y + by - .06, y + by, -10.9, -8.7, false); box(by < 1 ? 'sheet' : 'blanket', x + .18, x + 1.02, y + by, y + by + .14, -10.88, -8.72, false); box('sheet', x + .25, x + .95, y + by + .14, y + by + .24, -10.8, -10.4, false); box('blanket', x + .17, x + 1.04, y + by + .1, y + by + .17, -10.1, -8.7, false); }
  for (const a of [.18, 1.03]) for (const b of [-10.88, -8.72]) cyl('bars', x + a, y + .95, b, .025, 1.9);
  if (!y) solids.push({ x0: x + .15, x1: x + 1.05, y0: 0, y1: 1.9, z0: -10.9, z1: -8.7 });
  // sink + small shelf
  box('steel', x + 3.35, x + 3.84, y + .72, y + .9, -9.5, -9, false); cyl('steel', x + 3.6, y + .36, -9.25, .05, .72); box('wood', x + 3.55, x + 3.84, y + 1.5, y + 1.54, -9.8, -8.9, false);
  toiletGeo(x + 2.7, y).forEach(([m, g]) => put(m, g));
  // front: bars with a door gap (door leaf 1.9..2.9 on the ground floor)
  const gap = !y; for (let b = .15; b <= 3.86; b += .155) { if (gap && b > 1.35 && b < 2.62) continue; cyl('bars', x + b, y + 1.85, -7, .019, 3.7, 'y', 7); }
  for (const hy of [.06, 1.1, 2.35, 3.6]) { if (gap && hy < 2.3) { box('bars', x + .15, x + 1.38, y + hy - .03, y + hy + .03, -7.03, -6.97, false); box('bars', x + 2.6, x + 3.85, y + hy - .03, y + hy + .03, -7.03, -6.97, false); } else box('bars', x + .15, x + 3.85, y + hy - .035, y + hy + .035, -7.035, -6.965, false); }
  if (gap) { solids.push({ x0: x + .15, x1: x + 1.38, y0: 0, y1: 3.7, z0: -7.05, z1: -6.95, bars: 1 }, { x0: x + 2.6, x1: x + 3.85, y0: 0, y1: 3.7, z0: -7.05, z1: -6.95, bars: 1 }); cellDoor(x + 1.38, i); }
}
export function toiletGeo(x, y) {
  const a = new THREE.LatheGeometry([[.1, 0], [.13, .02], [.12, .2], [.21, .36], [.22, .42], [.17, .42], [.13, .3], [.02, .24]].map(p => new THREE.Vector2(...p)), 24); a.scale(1, 1, 1.18); a.translate(x, y, -10.62);
  const b = worldUV(new THREE.BoxGeometry(.46, .42, .2)); b.translate(x, y + .62, -10.9); const c = new THREE.CylinderGeometry(.06, .06, .2, 12); c.rotateX(Math.PI / 2); c.translate(x, y + .2, -10.88);
  return [['steel', a], ['steel', b], ['steel', c]];
}
function cellDoor(x, i, z = -6.92) {
  const g = []; const W = 1.22; for (let b = 0; b <= W; b += .15) { const c = new THREE.CylinderGeometry(.019, .019, 2.3, 7); c.translate(b, 1.17, 0); g.push(c.toNonIndexed()); }
  for (const h of [.05, 1.1, 2.3]) { const c = new THREE.BoxGeometry(W, .07, .06); c.translate(W / 2, h, 0); g.push(c.toNonIndexed()); } const l = new THREE.BoxGeometry(.14, .24, .1); l.translate(.1, 1.1, 0); g.push(l.toNonIndexed());
  const m = new THREE.Mesh(mergeGeometries(g), M.bars); m.position.set(x, 0, z); m.castShadow = true; scene.add(m);
  const s = { x0: x, x1: x + W, y0: 0, y1: 2.35, z0: z - .11, z1: z + .02 + (z > 0 ? .1 : 0), bars: 1, door: 1, open: true }; solids.push(s);
  doors['cell' + i] = { mesh: m, solid: s, x, slide: 1.2, t: 1, axis: 'x' };
}
const CAGE = ['sec', 'boiler', 'motor', 'back', 'court', 'wash'];
function door(name, x, z, w, axis, h) {
  const g = new THREE.Group(), W = w + .22, H = h + .05, cage = CAGE.includes(name), by = {}, add = (m, q) => (by[m] ||= []).push(q.index ? q.toNonIndexed() : q), bx = (m, u0, u1, y0, y1, t = .05, o = 0) => { const q = new THREE.BoxGeometry(u1 - u0, y1 - y0, t); q.translate((u0 + u1) / 2, (y0 + y1) / 2, o); add(m, worldUV(q)); };
  if (cage) { // welded frame, kick plate, round bars, lock box and handle
    bx('bars', -W / 2, -W / 2 + .2, 0, H, .07); bx('bars', W / 2 - .2, W / 2, 0, H, .07); bx('bars', -W / 2, W / 2, H - .16, H, .07); bx('bars', -W / 2, W / 2, 0, .34, .06); bx('steel', -W / 2 + .2, W / 2 - .2, .05, .3, .068); bx('bars', -W / 2, W / 2, 1.0, 1.1, .065); bx('bars', -W / 2, W / 2, 1.72, 1.78, .05);
    for (let u = -W / 2 + .29; u < W / 2 - .22; u += .115) { const q = new THREE.CylinderGeometry(.0135, .0135, H - .4, 10); q.translate(u, .3 + (H - .4) / 2, 0); add('bars', q); }
    bx('steel', W / 2 - .42, W / 2 - .13, .92, 1.24, .13); bx('dark', W / 2 - .31, W / 2 - .28, 1.0, 1.06, .136); for (const s of [1, -1]) { const q = new THREE.CylinderGeometry(.014, .014, .22, 10); q.translate(W / 2 - .2, 1.42, s * .075); add('steel', q); }
  } else { // plate door with ribs and rivets
    bx('door', -W / 2, W / 2, 0, H, .09); for (let k = 0; k < 4; k++) { const y = .1 + k * (H - .3) / 3; bx('door', -W / 2, W / 2, y, y + .11, .13); for (let u = -W / 2 + .12; u < W / 2; u += .3) { const q = new THREE.SphereGeometry(.014, 8, 6); q.scale(1, 1, 5.2); q.translate(u, y + .055, 0); add('steel', q); } } bx('steel', W / 2 - .5, W / 2 - .14, .95, 1.25, .15);
  }
  for (const m in by) { const o = new THREE.Mesh(mergeGeometries(by[m].map(q => { const r = new THREE.BufferGeometry(); for (const a of ['position', 'normal', 'uv']) r.setAttribute(a, q.attributes[a]); return r; })), m === 'door' ? (M.door ||= Object.assign(M.rust.clone(), { color: new THREE.Color(0x87938f) })) : M[m]); o.castShadow = o.receiveShadow = true; g.add(o); }
  if (axis === 'x') g.rotation.y = Math.PI / 2; g.position.set(x, 0, z); scene.add(g);
  const s = axis === 'x' ? { x0: x - .08, x1: x + .08, y0: 0, y1: h, z0: z - w / 2, z1: z + w / 2, door: 1, open: false } : { x0: x - w / 2, x1: x + w / 2, y0: 0, y1: h, z0: z - .08, z1: z + .08, door: 1, open: false }; if (cage) s.bars = 1;
  solids.push(s); doors[name] = { mesh: g, solid: s, x, z, slide: w + .1, t: 0, axis: axis === 'x' ? 'z' : 'x' };
  // steel jamb round the opening
  const j = .07, T = .17; if (axis === 'x') { box('bars', x - T, x + T, 0, h + j, z - w / 2 - j, z - w / 2 + .01, false); box('bars', x - T, x + T, 0, h + j, z + w / 2 - .01, z + w / 2 + j, false); box('bars', x - T, x + T, h - .01, h + j, z - w / 2 - j, z + w / 2 + j, false); } else { box('bars', x - w / 2 - j, x - w / 2 + .01, 0, h + j, z - T, z + T, false); box('bars', x + w / 2 - .01, x + w / 2 + j, 0, h + j, z - T, z + T, false); box('bars', x - w / 2 - j, x + w / 2 + j, h - .01, h + j, z - T, z + T, false); }
}
export let onDoor = () => { }; export const setOnDoor = f => onDoor = f;
const shut = (d, on) => { if (!grid) return; const s = d.solid; for (let x = s.x0 - .1; x <= s.x1 + .1; x += .25) for (let z = s.z0 - .2; z <= s.z1 + .2; z += .25) { const q = cellId(x, z); if (q >= 0 && !base[q]) grid[q] = on ? 1 : 0; } }; let base = null; export const strict = { on: true };
export function setDoor(n, open) { const d = doors[n]; d.base = open; if (strict.on && /^cell/.test(n)) shut(d, !open); if (d.solid.open !== open) { d.solid.open = open; onDoor(n, d, open); } }
// a guard passing through opens a door for a moment
export function passDoor(n) { const d = doors[n]; d.hold = 2.4; if (!d.solid.open) { d.solid.open = true; onDoor(n, d, true); } }
export function updateDoors(dt) { for (const k in doors) { const d = doors[k]; if (d.hold > 0 && (d.hold -= dt) <= 0 && !d.base) { d.solid.open = false; onDoor(k, d, false); } const to = d.solid.open ? 1 : 0; d.t += Math.sign(to - d.t) * Math.min(Math.abs(to - d.t), dt * 3.4); const o = (d.t * d.t * (3 - 2 * d.t)) * d.slide * .97; if (d.axis === 'x') d.mesh.position.x = d.x + o; else d.mesh.position.z = d.z + o; } }
function table(x, z) {
  box('steel', x - 1.1, x + 1.1, .74, .79, z - .42, z + .42, false); box('dark', x - .06, x + .06, 0, .74, z - .3, z + .3, false); solids.push({ x0: x - 1.1, x1: x + 1.1, y0: 0, y1: .8, z0: z - .42, z1: z + .42 });
  for (const a of [-.65, .65]) for (const b of [-.8, .8]) { cyl('steel', x + a, .45, z + b, .17, .04, 'y', 18); cyl('dark', x + a, .22, z + b, .035, .44); solids.push({ x0: x + a - .14, x1: x + a + .14, y0: 0, y1: .45, z0: z + b - .14, z1: z + b + .14 }); }
}
function cart(x, z) { box('canvas', x - .5, x + .5, .25, .95, z - .7, z + .7, false); box('sheet', x - .44, x + .44, .95, 1.08, z - .62, z + .62, false); solids.push({ x0: x - .5, x1: x + .5, y0: 0, y1: 1, z0: z - .7, z1: z + .7 }); for (const a of [-.4, .4]) for (const b of [-.6, .6]) { cyl('dark', x + a, .1, z + b, .09, .05, 'x', 14); } cyl('steel', x, .97, z - .7, .02, 1, 'x'); cyl('steel', x, .97, z + .7, .02, 1, 'x'); }
function truck(x, z, van) {
  box('truck', x - 1.25, x + 1.25, .75, .95, z - 3, z + 5.4, false); // open-backed canvas box, rear faces north
  box('canvas', x - 1.25, x - 1.15, .95, 3.1, z - 2.9, z + 3, false); box('canvas', x + 1.15, x + 1.25, .95, 3.1, z - 2.9, z + 3, false); box('canvas', x - 1.25, x + 1.25, 3.05, 3.15, z - 2.9, z + 3, false); box('truck', x - 1.25, x + 1.25, .95, 3.1, z + 2.95, z + 3.05, false);
  box('truck', x - 1.1, x + 1.1, .95, 2.6, z + 3.3, z + 5.4, false); box('glass', x - 1, x + 1, 1.7, 2.45, z + 5.38, z + 5.42, false); box('glass', x - 1.12, x + 1.12, 1.75, 2.4, z + 4, z + 5, false);
  for (const a of [-1.05, 1.05]) for (const b of [-1.6, 4.4]) { cyl('dark', x + a, .48, z + b, .48, .32, 'x', 24); cyl('steel', x + a, .48, z + b, .22, .34, 'x', 16); }
  box('sheet', x - 1, x + 1, .95, 1.7, z + .4, z + 2.6, false); box('blanket', x - .9, x + .1, .95, 1.4, z - .8, z + .3, false);
  solids.push({ x0: x - 1.3, x1: x + 1.3, y0: 0, y1: 3.1, z0: z - 3, z1: z + 5.5 }); if (!van) spots.truck = [x, z - 3.5];
}
function fence(x0, z0, x1, z1) {
  const L = Math.hypot(x1 - x0, z1 - z0), g = new THREE.PlaneGeometry(L, 4), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * L / 1, u.getY(i) * 4);
  if (x0 === x1) g.rotateY(Math.PI / 2); g.translate((x0 + x1) / 2, 2, (z0 + z1) / 2); put('fence', g);
  for (let d = 0; d <= L + .01; d += L / Math.round(L / 3)) cyl('steel', x0 + (x1 - x0) * d / L, 2.1, z0 + (z1 - z0) * d / L, .05, 4.3);
  const c = []; for (let t = 0; t <= L * 14; t++) { const a = t * .62, d = t / 14; c.push(new THREE.Vector3(x0 + (x1 - x0) * d / L + (x0 === x1 ? Math.cos(a) * .3 : 0), 4.35 + Math.sin(a) * .3, z0 + (z1 - z0) * d / L + (x0 === x1 ? 0 : Math.cos(a) * .3))); }
  put('steel', new THREE.TubeGeometry(new THREE.CatmullRomCurve3(c), Math.round(L * 22), .013, 3));
  solids.push({ x0: Math.min(x0, x1) - .08, x1: Math.max(x0, x1) + .08, y0: 0, y1: 4.5, z0: Math.min(z0, z1) - .08, z1: Math.max(z0, z1) + .08, bars: 1 });
}
function yard() {
  fence(22.4, -20, 58, -20); fence(58, -20, 58, -2); fence(58, 2, 58, 18); fence(22.4, 18, 58, 18); fence(22.4, -20, 22.4, -14.4);
  box('wall', 63, 64, 0, 7, -40, -2); box('wall', 63, 64, 0, 7, 2, 40); box('wall', 63, 64, 3.1, 7, -2, 2); box('wall', 20, 64, 0, 7, -27, -26); box('wall', 22, 64, 0, 7, 26, 27); box('dark', 62.8, 64.2, 7, 7.2, -40, 40, false);
  for (const [x, z] of [[61, -23.5], [61, 23]]) { box('wall', x - 1.2, x + 1.2, 0, 8, z - 1.2, z + 1.2); box('dark', x - 1.9, x + 1.9, 8, 8.3, z - 1.9, z + 1.9); box('glass', x - 1.5, x + 1.5, 8.9, 10.2, z - 1.5, z + 1.5, false); box('wall', x - 1.6, x + 1.6, 8.3, 8.9, z - 1.6, z + 1.6, false); box('dark', x - 2, x + 2, 10.2, 10.5, z - 2, z + 2, false); }
  // court
  for (const [a, b, c, d] of [[29, 45, -8, -7.9], [29, 45, 6, 6.1], [29, 29.1, -8, 6], [45, 45.1, -8, 6], [36.95, 37.05, -8, 6]]) box('white', a, b, .002, .008, c, d, false);
  cyl('steel', 28, 1.9, -1, .08, 3.8); box('white', 28.4, 28.46, 2.9, 4, -1.9, -.1, false); const h = new THREE.TorusGeometry(.23, .015, 8, 24); h.rotateX(Math.PI / 2); h.translate(28.75, 3.05, -1); put('red', h); solids.push({ x0: 27.9, x1: 28.1, y0: 0, y1: 4, z0: -1.1, z1: -.9 });
  // weights
  for (const [x, z] of [[50, -3], [50, 1], [53.5, -1]]) { box('dark', x - .2, x + .2, .42, .52, z - .8, z + .8, false); solids.push({ x0: x - .3, x1: x + .3, y0: 0, y1: 1, z0: z - .8, z1: z + .8 }); for (const a of [-.45, .45]) { cyl('bars', x + a, .55, z - .7, .03, 1.1); cyl('dark', x + a * 1.9, 1.1, z - .7, .22, .1, 'x', 20); } cyl('steel', x, 1.1, z - .7, .016, 2.1, 'x'); cyl('bars', x, .2, z + .5, .03, .4); }
  // sheds and cover
  for (const [x, z, w, d, hh] of [[30, -17, 3, 2, 1.5], [38, -13.5, 2.4, 1.6, 1.4], [45, -16.5, 3, 2, 1.5], [51, -12, 2, 2, 1.5], [33, 11, 3, 1.4, 1.2], [43, 13, 3, 1.4, 1.2]]) { box('rough', x, x + w, 0, hh, z, z + d); }
  box('rust', 48.5, 50.5, 0, 1.7, 9, 10.3); box('rust', 25, 27, 0, 1.6, -18.8, -17.4);
  // storm drain: the tunnel route's exit
  cyl('dark', 56, .02, -18, .62, .05, 'y', 28); const r = new THREE.TorusGeometry(.66, .07, 8, 30); r.rotateX(Math.PI / 2); r.translate(56, .03, -18); put('rust', r); for (let a = -.45; a <= .45; a += .15) box('rust', 56 + a - .025, 56 + a + .025, .04, .08, -18.55, -17.45, false); spots.drain = [56, -18];
  for (const [x, z] of [[31, 16.8], [57, 16.5], [57, -9], [24, -19]]) { cyl('steel', x, 4, z, .08, 8); box('lamp', x - .5, x + .5, 7.8, 8.1, z - .1, z + .1, false); lamps.push([x, 7.6, z, 1]); }
}
export const inside = (x, z) => insideAnnex(x, z) || (x > 22.2 && x < 29.7 && z > 8.5 && z < 17.6) || (x > -22.4 ? x < 22.2 && !(z > 17.2 && x > 0) && z < 19.3 && z > -14.4 : x > -70.3 && ((z > -15.3 && z < 15.3) || (z > 24 && z < 46.6)));
export const ground = (x, z) => !inside(x, z) ? 'dirt' : x > 22.2 ? 'tile' : (x > -22 && x < 0 && z > 7.2) || (x > -38 && x < -22.3 && z < -1.9) ? 'tile' : 'con';
/* segment test against solids. Bars and fences do not block sight. */
export function blocked(ax, ay, az, bx, by, bz, sight = true) {
  const dx = bx - ax, dy = by - ay, dz = bz - az; let best = 1; const mx0 = Math.min(ax, bx), mx1 = Math.max(ax, bx), mz0 = Math.min(az, bz), mz1 = Math.max(az, bz);
  for (const s of solids) {
    if (s.x0 > mx1 || s.x1 < mx0 || s.z0 > mz1 || s.z1 < mz0) continue;
    if (s.open || (sight && s.bars)) continue; let t0 = 0, t1 = best;
    if (Math.abs(dx) < 1e-6) { if (ax < s.x0 || ax > s.x1) continue; } else { let a = (s.x0 - ax) / dx, b = (s.x1 - ax) / dx; if (a > b) [a, b] = [b, a]; t0 = Math.max(t0, a); t1 = Math.min(t1, b); if (t0 > t1) continue; }
    if (Math.abs(dy) < 1e-6) { if (ay < s.y0 || ay > s.y1) continue; } else { let a = (s.y0 - ay) / dy, b = (s.y1 - ay) / dy; if (a > b) [a, b] = [b, a]; t0 = Math.max(t0, a); t1 = Math.min(t1, b); if (t0 > t1) continue; }
    if (Math.abs(dz) < 1e-6) { if (az < s.z0 || az > s.z1) continue; } else { let a = (s.z0 - az) / dz, b = (s.z1 - az) / dz; if (a > b) [a, b] = [b, a]; t0 = Math.max(t0, a); t1 = Math.min(t1, b); if (t0 > t1) continue; }
    if (t0 > 0 || sight) best = Math.min(best, t0);
  }
  return best; // 1 = clear
}
export function collide(p, r = .3) {
  for (let k = 0; k < 2; k++) for (const s of solids) {
    if (s.open || s.x0 > p.x + r || s.x1 < p.x - r || s.z0 > p.z + r || s.z1 < p.z - r || s.y0 > 1.7 || s.y1 < .2) continue; const cx = Math.max(s.x0, Math.min(p.x, s.x1)), cz = Math.max(s.z0, Math.min(p.z, s.z1)); let dx = p.x - cx, dz = p.z - cz; const d = Math.hypot(dx, dz);
    if (d >= r) continue; if (d > 1e-5) { p.x = cx + dx / d * r; p.z = cz + dz / d * r; } else { const l = p.x - s.x0, q = s.x1 - p.x, u = p.z - s.z0, w = s.z1 - p.z, m = Math.min(l, q, u, w); if (m === l) p.x = s.x0 - r; else if (m === q) p.x = s.x1 + r; else if (m === u) p.z = s.z0 - r; else p.z = s.z1 + r; }
  }
}
/* grid paths for the guards (doors count as open for them) */
export const GX = -72, GZ = -27, C = .5, W = 384, D = 150; export let grid; export const cellId = (x, z) => { const i = (x - GX) / C | 0, j = (z - GZ) / C | 0; return i < 0 || j < 0 || i >= W || j >= D ? -1 : j * W + i; };
export function buildGrid() { fill(); base = grid.slice(); }
function fill() { grid = new Uint8Array(W * D); for (let j = 0; j < D; j++) for (let i = 0; i < W; i++) { const x = GX + (i + .5) * C, z = GZ + (j + .5) * C; for (const s of solids) if (!s.door && s.y0 < 1.7 && s.y1 > .2 && x > s.x0 - .3 && x < s.x1 + .3 && z > s.z0 - .3 && z < s.z1 + .3) { grid[j * W + i] = 1; break; } } }
/* can a man walk this line without touching anything? */
export function free(ax, az, bx, bz) { const n = Math.ceil(Math.hypot(bx - ax, bz - az) / .22); for (let i = 1; i <= n; i++) { const x = ax + (bx - ax) * i / n, z = az + (bz - az) * i / n; if (grid[((z - GZ) / C | 0) * W + ((x - GX) / C | 0)]) return false; } return true; }
export function path(ax, az, bx, bz) {
  const id = (x, z) => { let i = Math.max(0, Math.min(W - 1, (x - GX) / C | 0)), j = Math.max(0, Math.min(D - 1, (z - GZ) / C | 0)); if (grid[j * W + i]) for (let r = 1; r < 5; r++) for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const q = (j + b) * W + i + a; if (grid[q] === 0) return q; } return j * W + i; };
  const s = id(bx, bz), e = id(ax, az), prev = new Int32Array(W * D).fill(-1), q = [s]; prev[s] = s;
  for (let h = 0; h < q.length && prev[e] < 0; h++) { const c = q[h], x = c % W; for (const [d, ok] of [[1, x < W - 1], [-1, x > 0], [W, 1], [-W, 1]]) { const n = c + d; if (ok && n >= 0 && n < W * D && !grid[n] && prev[n] < 0) { prev[n] = c; q.push(n); } } }
  if (prev[e] < 0) return null; const o = []; for (let c = e; c !== s; c = prev[c]) o.push([GX + (c % W + .5) * C, GZ + ((c / W | 0) + .5) * C]); o.push([bx, bz]);
  const free = (a, b) => { const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / .25); for (let i = 1; i < n; i++) { const x = a[0] + (b[0] - a[0]) * i / n, z = a[1] + (b[1] - a[1]) * i / n; if (grid[((z - GZ) / C | 0) * W + ((x - GX) / C | 0)]) return false; } return true; };
  const r = []; let i = 0; while (i < o.length - 1) { let j = Math.min(o.length - 1, i + 40); while (j > i + 1 && !free(o[i], o[j])) j--; r.push(o[j]); i = j; } return r.length ? r : [[bx, bz]];
}
