// Nine Out: the west wing, and the places things can be. Metres, same axes as world.js.
export const STATIONS = {
  kitchen: { at: [-2.5, 12.2], room: 'Kitchen', who: 'mateo', npc: [-2.5, 14.0, 3.1], raw: 'lard', part: 'grease', use: 'silences the exit hinges' },
  infirmary: { at: [-25.4, -12.2], room: 'Infirmary', who: 'doc', npc: [-26.8, -12.6, .8], raw: 'forms', part: 'medicine', use: 'keeps the team moving on the run' },
  workshop: { at: [-50.6, -12.6], room: 'Workshop', who: 'rafael', npc: [-49, -12.4, .4], raw: 'blade', part: 'cutters', use: 'cuts the exit lock' },
  laundry: { at: [17.6, 14.7], room: 'Laundry', who: 'kai', npc: [19.4, 14.5, 3.0], raw: 'sheets', part: 'rope', use: 'gets you down the far side' },
  library: { at: [-31.4, 8.2], room: 'Library', who: 'andre', npc: [-29.6, 8.2, -1.57], raw: 'mapscrap', part: 'map', use: 'shows where the exit is' },
  boiler: { at: [-50.2, 6.2], room: 'Boiler room', who: 'isaiah', npc: [-48.6, 5.2, 0], raw: 'fuse', part: 'battery2', use: 'powers the exit door' },
};
export const RAW = { lard: 'Tin of lard', forms: 'Signed medical form', blade: 'Hacksaw blade', sheets: 'Clean sheets', mapscrap: 'Torn map', fuse: 'Heavy fuse' };
export const PART = { grease: 'Grease', medicine: 'Medicine bag', cutters: 'Bolt cutters', rope: 'Rope', map: 'Escape map', battery2: 'Gate battery' };
/* x, y, z, watched, where */
export const SLOTS = [
  [15.6, .93, -9.25, 0, 'left in a cell near the east end of the block'], [26, 1.66, -18.1, 0, 'on the bins in the far north corner of the yard'], [-1.62, .96, 12.6, 1, 'in the kitchen, behind the canteen counter'], [15.95, 1.13, 3.35, 1, "on the guards' desk in the hall"],
  [-18.5, .83, 14.6, 0, 'on a table at the back of the canteen'], [34.5, 1.24, 11.4, 0, 'by the crates near the court'], [-4.3, 1, 9, 1, 'on the serving counter in the canteen'], [5.1, .83, 1.6, 0, 'on a table in the hall'],
  [-23.2, .92, -7.6, 1, 'on the infirmary counter'], [-43.8, .95, -13.8, 0, 'on a workshop bench'], [-33.2, .82, 7.5, 0, 'on a library table'], [53.5, .58, -1.6, 0, 'on a weight bench in the yard'], [-8.4, .83, 14.6, 0, 'on a table by the canteen wall'], [-24.2, .95, 13.6, 0, 'at the back of the library'], [-4.4, .93, -9.25, 0, 'on the sink in an empty cell'], [-16.4, .93, -9.25, 0, 'on the sink in the first cell'],
  [44.5, 1.24, 13.6, 0, 'on the crates at the south fence'], [-13.4, .83, 10.8, 0, 'on a middle table in the canteen'],
  [-36.4, .93, 44.25, 0, 'on the sink in an empty Block D cell'], [-33.4, .83, 33, 0, 'on a table in Block D'],
  // team mode only: locked or guarded rooms
  [6.5, .92, 9.2, 1, 'on the laundry shelves'], [-41.2, 1.02, 13.4, 1, 'at the back of the boiler room'], [-58.2, .95, -4.6, 1, 'on the security desk'], [-56, 1.14, 12.9, 1, 'on the garage crates'], [3.6, 1.14, 20.9, 1, 'on the crates in the loading dock'],
  // the Block D store: behind the shutter or the gap
  [-28.6, .99, 27, 1, 'in the Block D store'], [-24.4, .99, 31.6, 1, 'in the Block D store, on the far shelf'], [-26.4, .88, 34.6, 1, 'at the back of the Block D store'],
];
/* where men can stand or sit by day: x, z, facing, sits, watched area */
export const POSTS = [[-14.65, 2.4, Math.PI, 1], [40, 3.5, -2.2], [32.2, 10, -1.2], [-8.65, 11.8, Math.PI, 1], [-.35, 2.4, Math.PI, 1], [51.8, 1.6, -2], [-5.4, 13.4, -1.57], [9.5, 5.6, 2.9], [-47, -12.4, 0], [-26, 11.4, -2.4], [4.85, .8, 0, 1], [-18.65, 11.8, Math.PI, 1]];
export const NOTES = [[-20.8, .01, 6.2], [-34.1, .8, 7.7], [47.4, 1.5, -15.6], [-12.4, .8, 14.6], [8.4, .01, -8.4], [-24.9, .84, -13], [-52.6, 1.2, -7.8]];
/* loose vent covers: shortcuts between two rooms */
export const VENTS = [[[-39, 12.8], [-24, 4.2], 'the boiler room', 'the library'], [[-52.6, -5], [-23.4, -5], 'the workshop', 'the infirmary'], [[-21, 9.4], [-23.4, 9.8], 'the canteen', 'the library'], [[6.4, 16.2], [-1.4, 17.6], 'the laundry', 'the kitchen'], [[-55, 3.2], [-52.9, 3.2], 'the garage', 'the boiler room']];
export const FENCES = [{ cut: [57.4, -13], out: [59.2, -13], hatch: [60.6, 16] }, { cut: [57.4, 12], out: [59.2, 12], hatch: [60.6, -17] }, { cut: [37, -19.4], out: [37, -21.4], hatch: [56, -23.2] }, { cut: [48, 17.4], out: [48, 19.4], hatch: [27, 22.4] }];
export const SHELF = i => [-36.4 + (i % 3) * 4.2, i < 3 ? 10.6 : 4.0];
export const HOLD = [[-66, -12.8], [-59.2, -12.8]];
export const VAN = [-62, 8.5];
/* patrol country: loose nodes a guard may choose between */
export const ZONES = {
  cells: [[-20, -4.4, 2], [-14, -4.4, 1.5], [-10, -4.4, 1.6], [-3, -4.4, 1], [4, -4.4, 1.5], [11, -4.4, 1], [18, -4.4, 3]],
  hall: [[-19, 4.6, 3], [-11, -1, 1], [-4, 4.8, 2], [2, 0, 1], [9, 3.8, 2], [17, 5, 6], [20, 3.4, 4], [-20, 0, 4], [12, -2, 1]],
  canteen: [[-15.5, 9, 1], [-15.5, 17, 4], [-6, 17, 2], [-6, 9, 3], [-10.5, 12.8, 1], [-20.6, 13, 3]], kitchen: [[-2.6, 10, 3], [-2.6, 16.8, 4], [-6, 9.4, 2]],
  back: [[9, 9, 4], [9, 15, 2], [14, 14, 1], [20, 14.4, 5], [13, 9, 2], [20.6, 9, 3]], dock: [[4, 24, 3], [4, 29, 2], [18, 29, 3], [18, 21, 4], [10, 19, 2]],
  yard: [[26, 8, 2], [47, 8, 2], [47, -10, 2], [26, -11, 1], [36, -5, 1], [54, 14, 3], [54, -14, 4], [40, -16.4, 2], [31, 4, 1], [55, 0, 2]], pass: [[-18, -12.7, 3], [-6, -12.7, 1], [6, -12.7, 1], [19, -12.7, 5]],
  corridor: [[-24, 0, 2], [-30, .6, 2], [-38, 0, 1], [-46, -.6, 2], [-54, 0, 1], [-62, .4, 2], [-68.6, 0, 4]], infirmary: [[-30, -4, 2], [-24, -8, 3], [-34, -9, 2], [-30, -13.4, 3]], workshop: [[-46, -4, 2], [-40, -8, 3], [-46.5, -10, 2], [-52, -4, 3]], library: [[-30, 3.4, 2], [-24, 7, 3], [-37, 8.6, 2], [-29.6, 13.2, 3]], boiler: [[-46, 3.4, 2], [-40, 8, 3], [-46, 13.4, 2], [-52.8, 10, 3]], security: [[-62, -4, 3], [-56, -8, 3], [-68, -8, 3], [-62, -9.6, 5]], garage: [[-62, 3.4, 2], [-57, 8, 2], [-68, 5, 3], [-66, 13.4, 3], [-57, 13.8, 2]],
  court: [[-66, 19.5, 3], [-56, 18, 1], [-46, 20.6, 3], [-36, 18.4, 1], [-27, 19.6, 3], [-50, 17.4, 2]], dhall: [[-66, 28, 3], [-56, 31, 2], [-46, 27, 2], [-36, 30.6, 2], [-46, 35.6, 1], [-60, 35, 3], [-34, 36, 2]], dcells: [[-67, 39.4, 2], [-58, 39.4, 1.5], [-50, 39.4, 1.5], [-42, 39.4, 1.5], [-35, 39.4, 3]], store: [[-26.6, 29.4, 4], [-25, 33.6, 3], [-28, 33, 2]],
  east: [[60.4, -17, 3], [60.4, -8, 1], [60.4, 0, 2], [60.4, 9, 1], [60.4, 17, 3]], north: [[27, -23, 3], [36, -23, 1], [46, -23, 2], [57, -22.6, 3]], south: [[26, 22, 3], [36, 22, 1], [46, 22, 2], [57, 22, 3]],
};
/* Block D: a second cell block across the courtyard */
export const DCELLS = Array.from({ length: 8 }, (_, i) => ({ x: -66 + i * 4, z: 43.6 }));
export const SHUTTER = [-31, 30.4], GAP = { out: [-26, 22.6], in: [-26, 26.2] }, HATCH = [-46, 24.1];
function buildD(k) {
  const { box, cyl, wall, door, lamps, table, solids } = k, H = 5.2;
  box('ground', -70.3, -22, -.2, -.001, 15.3, 24, false); wall(-70.3, -70, 15.3, 46.6, H, false); wall(-22.6, -22.3, 19.3, 38, H, false); wall(-22.6, 0, 19.3, 19.6, 4, false);
  box('floor', -70, -22.6, -.2, 0, 24, 46.4, false); box('wall', -70.3, -22.3, H, H + .3, 23.9, 46.7);
  wall(-70, -47, 24, 24.3, H); wall(-45, -26.5, 24, 24.3, H); wall(-25.5, -22.3, 24, 24.3, H); box('wall', -47, -45, 2.6, H, 24, 24.3); box('rough', -26.5, -25.5, .75, H, 24, 24.3); // the gap: knee high
  wall(-70, -30.8, 46.3, 46.6, H, false); wall(-31, -30.7, 38, 46.6, H, false); wall(-31, -22.3, 37.8, 38, H, false);
  // store room, behind a heavy steel shutter
  wall(-31.2, -30.9, 24.3, 28.8, H); wall(-31.2, -30.9, 32, 38, H); box('wall', -31.2, -30.9, 2.5, H, 28.8, 32); door('shutter', -31.05, 30.4, 3.2, 'x', 2.5); door('dblock', -46, 24.15, 2, 'z', 2.6);
  for (const [x0, x1, z0, z1] of [[-30, -25.4, 26.6, 27.3], [-24.8, -23, 30.4, 33.4]]) { for (const y of [.1, .92, 1.7]) box('steel', x0, x1, y, y + .05, z0, z1, false); for (const a of [x0, x1 - .05]) for (const b of [z0, z1 - .05]) box('bars', a, a + .05, 0, 2.1, b, b + .05, false); solids.push({ x0, x1, y0: 0, y1: 1.75, z0, z1 }); for (let i = 0; i < 6; i++) { const q = i / 6; box(['wood', 'canvas', 'truck', 'red'][i % 4], x0 + .1 + (x1 - x0 - .9) * q, x0 + .1 + (x1 - x0 - .9) * q + .5, i % 2 ? .15 : 1.75, i % 2 ? .6 : 2.15, z0 + .1, z0 + .6, false); } }
  box('wood', -28, -25.6, 0, .85, 34.2, 35.2); for (const [x, z, h] of [[-30, 36, 1.2], [-24.4, 36.2, 1.1]]) box('wood', x, x + 1.1, 0, h, z, z + 1.1);
  // cells along the south side
  for (let i = 0; i <= 8; i++) { const x = -68 + i * 4; box('wall', x - .15, x + .15, 0, 4, 41.4, 46.3); box('paint', x - .162, x + .162, .1, 1.35, 41.41, 46.3, false); } box('wall', -70, -35.8, 4, H, 41.2, 46.3); box('wall', -70, -68.1, 0, 4, 41.4, 41.7); box('wall', -35.9, -30.8, 0, 4, 41.4, 41.7);
  for (let i = 0; i < 8; i++) { const x = -68 + i * 4; for (const by of [.5, 1.6]) { box('bars', x + .15, x + 1.05, by - .06, by, 43.6, 45.9, false); box('sheet', x + .18, x + 1.02, by, by + .14, 43.62, 45.88, false); box('blanket', x + .17, x + 1.04, by + .1, by + .17, 43.6, 45, false); } solids.push({ x0: x + .15, x1: x + 1.05, y0: 0, y1: 1.8, z0: 43.6, z1: 45.9 }); box('steel', x + 3.35, x + 3.84, .72, .9, 44, 44.5, false); cyl('steel', x + 3.6, .36, 44.25, .05, .72); cyl('steel', x + 2.7, .2, 45.7, .19, .4, 'y', 20); box('steel', x + 2.46, x + 2.94, .4, .84, 45.86, 46.1, false);
    for (let b = .15; b <= 3.86; b += .155) if (b < 1.35 || b > 2.62) cyl('bars', x + b, 1.95, 41.5, .019, 3.9, 'y', 7); for (const hy of [.06, 1.1]) { box('bars', x + .15, x + 1.38, hy - .03, hy + .03, 41.47, 41.53, false); box('bars', x + 2.6, x + 3.85, hy - .03, hy + .03, 41.47, 41.53, false); } for (const hy of [2.4, 3.8]) box('bars', x + .15, x + 3.85, hy - .035, hy + .035, 41.465, 41.535, false);
    solids.push({ x0: x + .15, x1: x + 1.38, y0: 0, y1: 3.8, z0: 41.45, z1: 41.55, bars: 1 }, { x0: x + 2.6, x1: x + 3.85, y0: 0, y1: 3.8, z0: 41.45, z1: 41.55, bars: 1 }); k.cellDoor(x + 1.38, 'd' + i, 41.42); }
  for (const [x, z] of [[-62, 31], [-52, 31], [-42, 31], [-34, 33]]) table(x, z); box('dark', -40, -36.4, 0, 1.05, 26, 26.4); box('steel', -40.1, -36.3, 1.05, 1.1, 25.9, 26.5, false); cyl('rust', -46, 4.8, 24.8, .1, 47, 'x'); cyl('steel', -46, 4.6, 25.1, .06, 47, 'x'); box('line', -68, -31.2, .002, .006, 39.9, 39.98, false);
  for (const x of [-64, -54, -44, -35]) { box('bars', x - .1, x + .1, 0, H, 38.4, 38.6); solids[solids.length - 1].bars = 1; box('lamp', x - .7, x + .7, 5.1, 5.16, 32, 32.3, false); lamps.push([x, 4.8, 32]); } box('lamp', -27, -25.8, 5.1, 5.16, 31, 31.3, false); lamps.push([-26.4, 4.7, 31]); for (const x of [-64, -46, -28]) { box('lamp', x - .3, x + .3, 3.6, 3.75, 15.32, 15.5, false); lamps.push([x, 3.5, 16.4]); }
  for (const [x, z] of [[-58, 20.4], [-40, 17.4], [-33, 21]]) box('rough', x, x + 2.6, 0, 1.25, z, z + 1.3); box('rust', -68.6, -66.8, 0, 1.6, 21.6, 23);
}
export function buildWing(k) {
  const { box, cyl, wall, door, lamps, table, solids } = k, X = -70.3;
  box('floor', -70, -22, -.2, 0, -1.9, 1.9, false); box('tile', -38, -22.3, -.2, .001, -15, -1.9, false); box('floor', -70, -38, -.2, 0, -15, -1.9, false); box('floor', -70, -22.3, -.2, 0, 1.9, 15, false);
  box('wall', X, -22.3, 4, 4.3, -15.3, 15.3); wall(X, -22.3, -15.3, -15, 4.1); wall(X, -31, 15, 15.3, 4.1); wall(-29.4, -22.3, 15, 15.3, 4.1); box('wall', -31, -29.4, 2.35, 4.1, 15, 15.3); door('court', -30.2, 15.15, 1.56, 'z', 2.35); wall(X, X + .3, -15, 5.6, 4.1); wall(X, X + .3, 11.4, 15, 4.1); box('wall', X, X + .3, 3.4, 4, 5.6, 11.4); wall(-22.6, -22.3, 1.9, 7.3, 4.1, false);
  wall(-22.62, -22.31, -15.3, -1.9, 4.1);
  for (const z of [-2, 1.8]) { let a = -70; for (const c of [-62, -46, -30]) { wall(a, c - .8, z, z + .2, 4); box('wall', c - .8, c + .8, 2.35, 4, z, z + .2); a = c + .8; } wall(a, -22.6, z, z + .2, 4); }
  for (const x of [-54.1, -38.1]) { wall(x, x + .2, -15, -2, 4); wall(x, x + .2, 2, 15, 4); }
  for (let x = -66; x < -22; x += 8) { box('lamp', x - .6, x + .6, 3.94, 3.98, -.14, .14, false); lamps.push([x, 3.7, 0]); } for (const x of [-62, -46, -30]) for (const z of [-8.4, 8.4]) { box('lamp', x - .8, x + .8, 3.94, 3.98, z - .16, z + .16, false); lamps.push([x, 3.6, z]); }
  cyl('rust', -46, 3.72, 1.5, .09, 47, 'x'); cyl('steel', -46, 3.55, -1.5, .06, 47, 'x'); box('line', -70, -22.4, .002, .006, 1.2, 1.28, false);
  door('sec', -62, -1.9, 1.56, 'z', 2.35); door('boiler', -46, 1.9, 1.56, 'z', 2.35); door('motor', -62, 1.9, 1.56, 'z', 2.35); door('gate', X + .15, 8.5, 5.7, 'x', 3.4);
  // infirmary
  for (const x of [-36.6, -33.2, -29.8]) { box('steel', x - .48, x + .48, .5, .56, -14.6, -12.6, false); box('sheet', x - .46, x + .46, .56, .7, -14.55, -12.65, false); box('white', x - .3, x + .3, .7, .8, -14.5, -14.1, false); box('blanket', x - .47, x + .47, .6, .73, -13.7, -12.62, false); for (const a of [-.44, .44]) for (const b of [-14.55, -12.65]) cyl('steel', x + a, .26, b, .02, .52); box('steel', x - .48, x + .48, .56, 1.0, -14.66, -14.6, false); solids.push({ x0: x - .5, x1: x + .5, y0: 0, y1: .8, z0: -14.7, z1: -12.6 }); cyl('steel', x + .9, 1.1, -14, .015, 2.2); box('sheet', x + 1.35, x + 1.4, .3, 2.1, -14.6, -12.4, false); cyl('steel', x + 1.37, 2.12, -13.5, .014, 2.3, 'z'); }
  box('white', -37.8, -37.1, 0, 2, -9.6, -6.4); box('glass', -37.09, -37.07, 1.1, 1.9, -9.5, -6.5, false); box('steel', -37.8, -37, .98, 1.02, -9.6, -6.4, false); box('white', -26.2, -24.6, 0, .8, -13.4, -12.6); box('steel', -26.3, -24.5, .8, .84, -13.5, -12.5, false); box('dark', -25.8, -25.2, .84, 1.24, -13.3, -13.22, false); box('white', -23.4, -22.65, 0, .85, -9, -6.6); box('steel', -23.5, -22.65, .85, .9, -9.1, -6.5, false); box('red', -29.55, -29.05, 1.5, 1.62, -2.04, -2.02, false); box('red', -29.36, -29.24, 1.31, 1.81, -2.04, -2.02, false);
  // workshop
  for (const [x0, x1, z0, z1] of [[-53.6, -48.6, -14.6, -13.7], [-45.6, -40.6, -14.6, -13.7], [-48.6, -44.6, -8.2, -7.2]]) { box('wood', x0, x1, .82, .92, z0, z1); box('dark', x0 + .1, x0 + .2, 0, .82, z0 + .1, z1 - .1, false); box('dark', x1 - .2, x1 - .1, 0, .82, z0 + .1, z1 - .1, false); box('bars', x0 + .4, x0 + .75, .92, 1.16, z0 + .3, z0 + .55, false); cyl('steel', x0 + .57, 1.06, z0 + .7, .02, .3, 'z'); } box('wood', -53.4, -41, 1.5, 2.6, -14.99, -14.95, false); for (let x = -53; x < -41.4; x += .55) { const h = .2 + ((x * 7.3) % 1 + 1) % 1 * .35; box(((x * 3) | 0) % 2 ? 'steel' : 'red', x, x + .06, 2.4 - h, 2.4, -14.94, -14.9, false); } for (let x = -41.6; x < -38.6; x += .6) { box('truck', x, x + .56, 0, 1.9, -5.2, -4.6); box('dark', x + .46, x + .5, .9, 1.05, -5.22, -5.2, false); } box('rust', -53.4, -52, 0, 1.2, -9.6, -7.4); cyl('steel', -52.7, 1.5, -8.5, .3, .6, 'z', 20);
  // security, with two holding cells
  for (const x of [-69.9, -63, -62.5, -55.6]) { box('wall', x - .1, x + .1, 0, 4, -15, -11); } for (const a of [-69.8, -62.4]) { for (let b = 0; b <= 6.7; b += .16) cyl('bars', a + b, 1.95, -11, .02, 3.9, 'y', 6); for (const y of [.1, 1.2, 2.4, 3.8]) box('bars', a, a + 6.75, y - .03, y + .03, -11.03, -10.97, false); solids.push({ x0: a, x1: a + 6.8, y0: 0, y1: 3.9, z0: -11.06, z1: -10.94, bars: 1 }); box('sheet', a + .4, a + 2.3, .4, .52, -14.8, -14.1, false); }
  box('dark', -59.6, -55.4, 0, .9, -5.2, -4.2); box('steel', -59.7, -55.3, .9, .94, -5.3, -4.1, false); for (let i = 0; i < 5; i++) { box('dark', -59.4 + i * .8, -58.8 + i * .8, 1.05, 1.5, -5.1, -5.02, false); box('glass', -59.37 + i * .8, -58.83 + i * .8, 1.08, 1.47, -5.02, -5.01, false); } box('truck', -69.7, -69.1, 0, 2, -9, -3); for (let z = -8.8; z < -3.2; z += .7) box('dark', -69.09, -69.07, .2, 1.8, z, z + .02, false);
  for (const [x, z] of [[-69.0, -6], [20.4, 11.2]]) if (x > 0) { box('truck', 21.3, 21.95, 0, 1.95, 10, 12.4); for (let q = 10.05; q < 12.3; q += .6) box('dark', 21.28, 21.3, .2, 1.8, q + .5, q + .54, false); }
  // library: six tall shelves, one of them hides something
  const tint = ['red', 'wood', 'truck', 'canvas', 'dark', 'sheet', 'paint']; for (let s = 0; s < 6; s++) { const [x, z] = SHELF(s), b = s < 3 ? z + .4 : z - .8; box('wood', x - 1.3, x + 1.3, 0, 2.5, b + .34, b + .4); for (const e of [-1.3, 1.24]) box('wood', x + e, x + e + .06, 0, 2.5, b, b + .4, false); for (let y = .08; y < 2.5; y += .48) { box('wood', x - 1.24, x + 1.24, y, y + .04, b, b + .38, false); if (y < 2.2) for (let q = -1.2, i = 0; q < 1.15; i++) { const w = .035 + ((s * 13 + i * 7 + (y * 10 | 0) * 5) % 9) * .005, h = .26 + ((i * 11 + s * 5) % 7) * .022; if ((i * 5 + s + (y * 4 | 0)) % 11) box(tint[(i * 3 + s * 2 + (y * 9 | 0)) % 7], x + q, x + q + w, y + .04, y + .04 + h, b + .08, b + .32, false); q += w + .006; } } solids.push({ x0: x - 1.3, x1: x + 1.3, y0: 0, y1: 2.5, z0: b, z1: b + .4 }); }
  table(-33.4, 7.6); table(-28.2, 8.2); box('wood', -24.4, -23.6, 0, .9, 11, 14.4);
  // boiler room
  for (const [x, z] of [[-42, 6.4], [-42, 10.6]]) { cyl('rust', x, 1.6, z, 1.25, 3.2, 'y', 28); cyl('steel', x, .3, z, 1.33, .12, 'y', 28); cyl('steel', x, 2.7, z, 1.33, .12, 'y', 28); cyl('steel', x + 1.28, 1.5, z, .16, .06, 'x', 18); solids.push({ x0: x - 1.15, x1: x + 1.15, y0: 0, y1: 3.3, z0: z - 1.15, z1: z + 1.15 }); cyl('rust', x, 3.5, z, .22, 1); } box('truck', -53.8, -53, 0, 2.2, 4.6, 8); for (let z = 4.8; z < 7.8; z += .75) { box('dark', -52.99, -52.97, 1, 1.9, z, z + .6, false); box('red', -52.98, -52.95, 1.3, 1.38, z + .26, z + .34, false); } box('red', -52.6, -49.6, .2, 1.3, 11, 12.6); box('dark', -52.7, -49.5, 0, .2, 10.9, 12.7, false); cyl('steel', -51.1, 2.2, 11.8, .09, 1.9); box('rust', -41.9, -40.4, 0, 1, 13, 14.8);
  // garage
  k.truck(VAN[0], VAN[1] - .6, 1); for (const [x, z] of [[-55.6, 12.4], [-56.8, 13.6]]) box('wood', x - .6, x + .6, 0, 1.12, z, z + 1.1); for (let i = 0; i < 4; i++) { cyl('red', -68.9 + i * .72, .45, 14.3, .3, .9, 'y', 18); solids.push({ x0: -69.2 + i * .72, x1: -68.6 + i * .72, y0: 0, y1: .9, z0: 14, z1: 14.6 }); } for (let z = 5.6; z <= 11.4; z += .4) cyl('steel', X - .05, 1.7, z, .02, 3.4);
  buildD(k);
  // apron outside the garage and the outer west wall
  box('ground', -96, -70.3, -.2, -.001, -40, 52, false); box('wall', -90, -89, 0, 7, -40, 52);
}
