// Nine Out: every run is dealt from a seed: routes, items, men, weather, passages, clues.
import { SLOTS, POSTS, NOTES, VENTS, FENCES } from './wing.js';
export function rng(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export const newSeed = () => 1 + Math.floor(Math.random() * 899999);
const shuffle = (a, r) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = r() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };
export const ITEM_IDS = ['glasses', 'letter', 'clay', 'battery', 'queen', 'wraps', 'soap', 'thread'], MEN = ['isaiah', 'rafael', 'malik', 'dez', 'andre', 'terrence', 'mateo', 'kai'];
export const ROUTE = {
  dig: { name: 'The tunnel', hint: 'There is a loose slab in the floor of your cell. Isaiah has a bar, Rafael makes chisels, and it only works after lights out.' },
  truck: { name: 'The laundry truck', hint: 'A laundry truck loads behind the back room from 16:00 to 18:00. Mateo can get the key, and Kai can dress you for it.' },
  fence: { name: 'The yard fence', hint: 'One stretch of the yard fence is rusted through. Cutters would open it, then it is a short run to a storm hatch.' },
  crypt: { name: 'The library passage', hint: 'The library was built over an old drain. One shelf still swings if you have a crank handle.' },
  van: { name: 'The garage van', hint: 'The van in the west garage has no fuel. Fill it, get in, and hold on while the gate opens.' },
};
export function makeRun(seed) {
  const r = rng(seed), keys = Object.keys(ROUTE), routes = seed ? shuffle(keys, r).slice(0, 2) : ['dig', 'truck'];
  const free = seed ? shuffle(SLOTS.map((_, i) => i).slice(0, 20), r) : [0, 1, 2, 3, 4, 5, 6, 7, 16, 17], slot = {}; ITEM_IDS.forEach((k, i) => slot[k] = free[i]); slot.fuel = seed ? 25 + (r() * 3 | 0) : 17;
  const po = seed ? shuffle(POSTS.map((_, i) => i), r) : POSTS.map((_, i) => i), post = {}; MEN.forEach((k, i) => post[k] = po[i]);
  // Rafael makes whatever this run's routes need
  const makes = routes.map(q => ({ dig: 'chisel', fence: 'cutters', crypt: 'crank', van: 'picks' })[q]).filter(Boolean); if (!makes.length) makes.push('picks');
  const shelf = r() * 6 | 0, fence = r() * 4 | 0, notes = shuffle(NOTES.map((_, i) => i), r).slice(0, 4), vents = shuffle(VENTS.map((_, i) => i), r).slice(0, 3);
  const ord = ['first', 'second', 'third'], clue = [ROUTE[routes[0]].hint, ROUTE[routes[1]].hint, routes.includes('crypt') ? `"The ${ord[shelf % 3]} shelf from the west, ${shelf < 3 ? 'far' : 'near'} row. The others only make noise."` : `"Behind a loose cover in ${VENTS[vents[0]][2]} you can crawl to ${VENTS[vents[0]][3]}."`, `"A second crawl runs between ${VENTS[vents[1]][2]} and ${VENTS[vents[1]][3]}. Bring something to pry with."`];
  const day = []; for (let i = 0; i < 40; i++) { const x = r(); day.push(x < .34 ? 'clear' : x < .52 ? 'cloud' : x < .72 ? 'rain' : x < .88 ? 'storm' : 'fog'); } if (!seed) day[0] = 'clear'; else day[0] = ['clear', 'cloud', 'rain'][r() * 3 | 0];
  return { seed, routes, slot, post, makes, shelf, fence, notes, vents, clue, day, site: FENCES[fence] };
}
const SKY = { clear: { rain: 0, cloud: .05, fog: 0, wind: .1 }, cloud: { rain: 0, cloud: .8, fog: .1, wind: .35 }, rain: { rain: .6, cloud: 1, fog: .2, wind: .5 }, storm: { rain: 1, cloud: 1, fog: .22, wind: 1 }, fog: { rain: 0, cloud: .65, fog: 1, wind: 0 } };
/* weather changes every three game hours, easing between blocks */
export function sky(run, day, min) { const h = ((day - 1) * 1440 + min) / 180, i = Math.floor(h), f = Math.min(1, (h - i) / .22), a = SKY[run.day[(i + 39) % 40]], b = SKY[run.day[i % 40]], o = { kind: run.day[i % 40] }; for (const k in a) o[k] = a[k] + (b[k] - a[k]) * f; return o; }
/* who you play. Numbers multiply the base values. */
export const ROLES = {
  strong: { name: 'Bodybuilder', does: 'Lifts shutters and breaks doors. Loud and easy to see.', body: 'b', face: 'terrence', walk: .97, run: .94, stam: .9, noise: 1.35, seen: 1.2, lift: 1, pick: .7, hold: 1 },
  slim: { name: 'Slim', does: 'Fits through gaps nobody else can. Weak at lifting.', body: 'n', face: 'g4', walk: 1.04, run: 1.03, stam: 1, noise: .85, seen: .85, lift: 0, pick: 1, gap: 1 },
  picker: { name: 'Lock picker', does: 'Opens locks fast and quietly.', body: 'n', face: 'g2', walk: 1, run: .98, stam: 1, noise: .95, seen: 1, lift: 0, pick: 3.4 },
  runner: { name: 'Runner', does: 'Outruns guards and never tires for long.', body: 'n', face: 'g1', walk: 1.06, run: 1.12, stam: 1.9, noise: 1.1, seen: 1, lift: 0, pick: .8 },
  medic: { name: 'Medic', does: 'Frees caught friends fast. Carries one more item.', body: 'n', face: 'g0', walk: 1, run: 1, stam: 1.1, noise: 1, seen: 1, lift: 0, pick: 1, free: 3, carry: 1 },
  insider: { name: 'Inside man', does: 'Starts in a guard uniform. Fools guards at a distance, never up close.', body: 'n', face: 'you', walk: 1, run: .97, stam: .95, noise: 1, seen: 1, lift: 0, pick: 1, uniform: 1 },
  ghost: { name: 'Ghost', does: 'Nearly silent, and guards are slow to notice him.', body: 'n', face: 'g3', walk: 1, run: .96, stam: 1, noise: .45, seen: .68, lift: 0, pick: .9 },
};
/* team mode deal: where each part starts, which exit, all from one seed */
export function makeTeam(seed) { const r = rng(seed * 7 + 3), rawAt = {}, all = SLOTS.map((_, i) => i), store = all.slice(-3), rest = shuffle(all.slice(0, -3), r), raws = shuffle(['lard', 'forms', 'blade', 'sheets', 'mapscrap', 'fuse'], r); raws.forEach((k, i) => rawAt[k] = i < 3 ? store[i] : rest[i]); return { rawAt, exit: r() * 4 | 0, vents: [0, 1, 2, 3, 4], storm: r() < .6 }; }
export const EXITS = [{ at: [56, -18], name: 'the storm drain in the north-east corner of the yard' }, { at: [-69.4, 8.5], name: 'the garage gate at the far west' }, { at: [13, 20], name: 'the loading dock' }, { at: [-68, 20], name: 'the old hatch at the west end of the courtyard' }, { at: [128.4, 0], name: 'the delivery gate past Block E' }];
