// Nine Out: the washroom block beside the yard door. Toilets, urinals, sinks, showers.
import * as THREE from 'three';
export const URINALS = [10.4, 11.7, 13.0].map(z => ({ x: 22.62, z })), STALLS = [10.1, 11.7, 13.3].map(z => ({ x: 28.95, z })), SHOWERS = [23.6, 25.2, 26.8, 28.4].map(x => ({ x, z: 16.9 })), WC_IN = [26, 9.6];
const lathe = (P, s = 24) => new THREE.LatheGeometry(P.map(p => new THREE.Vector2(...p)), s);
export function buildWash(k) {
  const { box, cyl, wall, door, lamps, solids, put } = k, X0 = 22.3, X1 = 29.6, Z0 = 8.6, Z1 = 17.5, H = 3.4;
  box('tile', X0, X1, -.2, .012, Z0, Z1, false); box('wall', 22.2, 29.8, H, H + .25, 8.4, 17.7);
  wall(X0, 25.2, Z0 - .15, Z0 + .15, H, false); wall(26.8, 29.75, Z0 - .15, Z0 + .15, H, false); box('wall', 25.2, 26.8, 2.35, H, Z0 - .15, Z0 + .15); wall(29.45, 29.75, Z0, Z1, H, false); wall(X0, 29.75, Z1 - .15, Z1 + .15, H, false);
  // tiles to shoulder height
  box('tile', X0, X0 + .03, 0, 2.1, Z0, Z1, false); box('tile', 29.42, 29.45, 0, 2.1, Z0, Z1, false); box('tile', X0, 29.45, 0, 2.5, Z1 - .18, Z1 - .15, false); box('tile', X0, 25.1, 0, 2.1, Z0 + .15, Z0 + .18, false); box('tile', 26.9, 29.45, 0, 2.1, Z0 + .15, Z0 + .18, false); for (const [a, b, c, d] of [[X0, X0 + .045, Z0, Z1], [29.405, 29.45, Z0, Z1]]) box('dark', a, b, 2.1, 2.14, c, d, false);
  door('wash', 26, Z0, 1.56, 'z', 2.35);
  // urinals: a tall bowl you can aim at
  for (const u of URINALS) { box('white', 22.33, 22.42, .45, 1.35, u.z - .24, u.z + .24, false); for (const s of [-1, 1]) box('white', 22.4, 22.66, .5, 1.25, u.z + s * .22 - .025, u.z + s * .22 + .025, false); box('white', 22.4, 22.72, .42, .5, u.z - .245, u.z + .245, false); box('white', 22.68, 22.73, .42, .66, u.z - .245, u.z + .245, false); cyl('steel', 22.36, 1.55, u.z, .018, .4); cyl('steel', 22.4, 1.44, u.z, .03, .06, 'x', 14); cyl('dark', 22.55, .505, u.z, .04, .012, 'y', 18); solids.push({ x0: X0, x1: 22.72, y0: 0, y1: 1.4, z0: u.z - .27, z1: u.z + .27 }); box('steel', 22.33, 22.85, .7, 1.5, u.z + .63, u.z + .65, false); }
  // stalls with low walls between the toilets
  for (const s of STALLS) { cyl('white', s.x, .2, s.z, .15, .4, 'y', 22, .19); cyl('white', s.x, .4, s.z, .21, .05, 'y', 26); cyl('dark', s.x, .427, s.z, .15, .006, 'y', 26); box('white', 29.2, 29.42, .4, .86, s.z - .22, s.z + .22, false); cyl('steel', 29.18, .78, s.z + .14, .012, .07, 'x'); cyl('white', 29.3, .95, s.z - .5, .055, .1, 'z', 18); solids.push({ x0: 28.72, x1: 29.45, y0: 0, y1: .8, z0: s.z - .22, z1: s.z + .22 }); } for (const z of [9.3, 10.9, 12.5, 14.1]) { box('paint', 27.9, 29.45, .15, 1.45, z - .03, z + .03); cyl('steel', 27.9, .75, z, .025, 1.5); }
  // sinks and a long mirror by the door
  for (const x of [23.2, 24.2]) { box('white', x - .26, x + .26, .74, .9, Z0 + .18, Z0 + .6, false); box('dark', x - .19, x + .19, .895, .905, Z0 + .24, Z0 + .54, false); cyl('steel', x, .98, Z0 + .24, .014, .16); solids.push({ x0: x - .26, x1: x + .26, y0: 0, y1: .9, z0: Z0 + .1, z1: Z0 + .6 }); } box('glass', 22.8, 24.6, 1.25, 1.95, Z0 + .18, Z0 + .195, false);
  // showers behind a chest-high wall
  box('wall', X0 + 1.5, 29.45, 0, 1.18, 15.05, 15.2); box('tile', X0 + 1.5, 29.45, 0, 1.18, 15.03, 15.05, false); box('tile', X0 + 1.5, 29.45, 1.18, 1.21, 15.02, 15.23, false); for (const s of SHOWERS) { cyl('steel', s.x, 1.65, Z1 - .2, .014, 1.3); cyl('steel', s.x, 2.28, Z1 - .33, .012, .3, 'z'); cyl('steel', s.x, 2.24, Z1 - .5, .07, .03, 'y', 18, .03); cyl('steel', s.x, 1.15, Z1 - .22, .04, .05, 'z', 14); cyl('dark', s.x, .014, Z1 - .55, .07, .006, 'y', 18); }
  for (const z of [11.6, 15.9]) { box('lamp', 25.3, 26.7, H - .05, H - .02, z - .12, z + .12, false); lamps.push([26, H - .2, z]); } cyl('rust', 25.8, 3.15, 14.6, .05, 7, 'x'); cyl('steel', 22.5, 3.0, 13, .035, 8.5, 'z');
}
