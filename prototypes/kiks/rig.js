// Bzik: kreslená postavička ako kód. Každý výraz, póza aj pohyb je len sada čísel, takže vyzerá vždy rovnako.
const INK = '#1A0F2E', LIME = '#C8FA2E', LIME2 = '#8FD400', PINK = '#FF4F8B', CYAN = '#3DE0FF';
const D = (n) => (+n).toFixed(1);
let _uid = 0;
function eye(cx, cy, r, o, square, id) {
  const open = o.open, lx = o.lx * r * .42, ly = o.ly * r * .42, ps = r * (square ? .40 : .42) * o.pupil;
  const p = square
    ? `<rect x="${D(cx + lx - ps)}" y="${D(cy + ly - ps)}" width="${D(ps * 2)}" height="${D(ps * 2)}" fill="${INK}"/><rect x="${D(cx + lx - ps * .7)}" y="${D(cy + ly - ps * .7)}" width="${D(ps * .62)}" height="${D(ps * .62)}" fill="#fff"/>`
    : `<circle cx="${D(cx + lx)}" cy="${D(cy + ly)}" r="${D(ps)}" fill="${INK}"/><circle cx="${D(cx + lx - ps * .34)}" cy="${D(cy + ly - ps * .36)}" r="${D(ps * .34)}" fill="#fff"/>`;
  const top = cy - r - 12, lidH = (r * 2 + 24) * (1 - open) * .62 + (o.lid || 0) * r, botH = (r * 2 + 24) * (1 - open) * .40 + (o.under || 0) * r;
  const tilt = o.tilt || 0;
  const lid = lidH > 1 ? `<g transform="rotate(${D(tilt)} ${cx} ${cy})"><rect x="${D(cx - r * 1.5)}" y="${D(top - r)}" width="${D(r * 3)}" height="${D(lidH + r)}" fill="${LIME2}"/><line x1="${D(cx - r * 1.5)}" x2="${D(cx + r * 1.5)}" y1="${D(top + lidH)}" y2="${D(top + lidH)}" stroke="${INK}" stroke-width="12"/></g>` : '';
  const bot = botH > 1 ? `<rect x="${D(cx - r * 1.5)}" y="${D(cy + r + 12 - botH)}" width="${D(r * 3)}" height="${D(botH + r)}" fill="${LIME2}"/><line x1="${D(cx - r * 1.5)}" x2="${D(cx + r * 1.5)}" y1="${D(cy + r + 12 - botH)}" y2="${D(cy + r + 12 - botH)}" stroke="${INK}" stroke-width="12"/>` : '';
  return `<clipPath id="${id}"><circle cx="${cx}" cy="${cy}" r="${r}"/></clipPath><circle cx="${cx}" cy="${cy}" r="${r}" fill="#fff"/><g clip-path="url(#${id})">${p}${lid}${bot}</g><circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${INK}" stroke-width="14"/>`;
}
function mouth(kind, open, id) {
  const y = 92, s = `stroke="${INK}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"`;
  if (kind === 'talk') {
    const w = 50 + 18 * Math.sin(open * 9), h = 8 + open * 74;
    return `<clipPath id="${id}"><ellipse cx="6" cy="${y + 6}" rx="${D(w)}" ry="${D(h / 2 + 5)}"/></clipPath><ellipse cx="6" cy="${y + 6}" rx="${D(w)}" ry="${D(h / 2 + 5)}" fill="#5B1140" ${s}/><g clip-path="url(#${id})"><ellipse cx="6" cy="${D(y + 6 + h * .5)}" rx="${D(w * .72)}" ry="${D(h * .34)}" fill="${PINK}"/>${h > 26 ? `<rect x="14" y="${D(y + 6 - h / 2 - 8)}" width="26" height="24" rx="4" fill="#fff"/>` : ''}</g>`;
  }
  const P = {
    smile: `<path d="M-62 ${y - 8} Q6 ${y + 58} 74 ${y - 14}" fill="none" ${s}/>`,
    grin: `<path d="M-74 ${y - 16} Q6 ${y + 14} 86 ${y - 22} Q78 ${y + 70} 6 ${y + 72} Q-66 ${y + 66} -74 ${y - 16}Z" fill="#5B1140" ${s}/><path d="M-34 ${y + 52} Q6 ${y + 22} 50 ${y + 50} Q30 ${y + 68} 6 ${y + 68} Q-20 ${y + 67} -34 ${y + 52}Z" fill="${PINK}"/><path d="M14 ${y - 4} l30 -3 l-2 26 l-26 1Z" fill="#fff" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/>`,
    sad: `<path d="M-54 ${y + 30} Q6 ${y - 28} 66 ${y + 26}" fill="none" ${s}/>`,
    flat: `<path d="M-48 ${y + 8} L60 ${y + 2}" fill="none" ${s}/>`,
    wavy: `<path d="M-64 ${y + 10} q16 -26 32 0 t32 0 t32 0 t32 0" fill="none" ${s}/>`,
    o: `<ellipse cx="6" cy="${y + 12}" rx="30" ry="38" fill="#5B1140" ${s}/>`,
    scream: `<path d="M-70 ${y - 6} Q6 ${y - 30} 82 ${y - 10} Q92 ${y + 82} 6 ${y + 84} Q-80 ${y + 80} -70 ${y - 6}Z" fill="#5B1140" ${s}/><path d="M-40 ${y + 60} Q6 ${y + 18} 56 ${y + 58} Q40 ${y + 80} 6 ${y + 80} Q-26 ${y + 79} -40 ${y + 60}Z" fill="${PINK}"/><path d="M12 ${y - 13} l32 1 l-3 28 l-27 0Z" fill="#fff" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/>`,
    smirk: `<path d="M-40 ${y + 14} Q20 ${y + 26} 78 ${y - 18}" fill="none" ${s}/><path d="M66 ${y - 30} q18 6 20 24" fill="none" ${s}/>`,
  };
  return P[kind] || P.smile;
}
function limb(x1, y1, x2, y2, bend, w = 30) {
  const mx = (x1 + x2) / 2 + bend, my = (y1 + y2) / 2 + Math.abs(bend) * .5;
  const d = `M${D(x1)} ${D(y1)} Q${D(mx)} ${D(my)} ${D(x2)} ${D(y2)}`;
  return `<path d="${d}" fill="none" stroke="${INK}" stroke-width="${w + 26}" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${LIME}" stroke-width="${w}" stroke-linecap="round"/>`;
}
function antenna(bx, by, tx, ty, cap) {
  const droop = ty > -270, d = `M${bx} ${by} Q${D(droop ? bx + (tx - bx) * .35 : (bx + tx) / 2 + (tx - bx) * .1)} ${D(droop ? Math.min(by, ty) - 95 : (by + ty) / 2 - 10)} ${D(tx)} ${D(ty)}`;
  return `<path d="${d}" fill="none" stroke="${INK}" stroke-width="34" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${LIME2}" stroke-width="10" stroke-linecap="round"/>
  <ellipse cx="${D(tx)}" cy="${D(ty + 10)}" rx="58" ry="44" fill="${INK}"/><ellipse cx="${D(tx)}" cy="${D(ty)}" rx="50" ry="34" fill="${cap}" stroke="${INK}" stroke-width="12"/><ellipse cx="${D(tx)}" cy="${D(ty)}" rx="27" ry="17" fill="none" stroke="${INK}" stroke-width="7" opacity=".55"/>`;
}
function wing(side, flap) {
  const k = 22, c = [[0, 0], [2, 0], [2, -2], [4, -2], [4, -4], [7, -4], [7, -3], [8, -3], [8, 0], [7, 0], [7, 2], [5, 2], [5, 3], [2, 3], [2, 2], [0, 2]];
  const pts = c.map(([x, y]) => `${x * k},${y * k}`).join(' ');
  return `<g transform="translate(${side * 150} -20) scale(${side} 1) rotate(${D(-18 + flap * 26)})"><polygon points="${pts}" fill="#BDF4FF" stroke="${INK}" stroke-width="12" stroke-linejoin="round"/><path d="M${3 * k} 0h${2 * k}v-${2 * k}" fill="none" stroke="#fff" stroke-width="10"/></g>`;
}
const BASE = { x: 540, y: 760, s: 1, rot: 0, squash: 0, flap: 0, ant: 0, mouth: 'smile', talk: 0, cheeks: 1, body: null, shadow: 1,
  L: {}, R: {}, handL: [-250, 120], handR: [250, 120], bendL: -40, bendR: 40, feet: 1, lift: 0, sweat: 0, tears: 0, back: '', front: '', alpha: 1 };
const EYE = { open: 1, lx: 0, ly: 0, pupil: 1, tilt: 0, lid: 0, under: 0 };
const MOODS = {
  happy: { mouth: 'grin', handL: [-262, -30], handR: [262, -40], bendL: -50, bendR: 50 },
  calm: { mouth: 'smile' },
  shock: { mouth: 'scream', L: { pupil: .5 }, R: { pupil: .5 }, handL: [-190, -10], handR: [190, -20], bendL: -110, bendR: 110, ant: 1, cheeks: 0 },
  angry: { mouth: 'wavy', L: { lid: .62, tilt: 20, ly: .3 }, R: { lid: .62, tilt: -20, ly: .3 }, handL: [-230, 150], handR: [230, 150], bendL: -70, bendR: 70 },
  smug: { mouth: 'smirk', L: { lid: .75, lx: .5 }, R: { lid: .75, lx: .5 }, handL: [-120, 170], handR: [130, 170], bendL: -130, bendR: 130 },
  sad: { mouth: 'sad', L: { lid: .35, tilt: -16, ly: .55 }, R: { lid: .35, tilt: 16, ly: .55 }, ant: -1.6, tears: 1, handL: [-215, 190], handR: [215, 190], bendL: -20, bendR: 20 },
  sleepy: { mouth: 'flat', L: { lid: 1.05, ly: .5 }, R: { lid: 1.25, ly: .5 }, ant: -1.2, handL: [-210, 200], handR: [210, 200], bendL: -14, bendR: 14 },
  obsessed: { mouth: 'grin', L: { pupil: 1.55 }, R: { pupil: 1.6 }, handL: [-150, 60], handR: [150, 60], bendL: -140, bendR: 140, ant: .6 },
  nervous: { mouth: 'wavy', L: { lx: .8, pupil: .7 }, R: { lx: .8, pupil: .7 }, sweat: 1, handL: [-80, 190], handR: [90, 190], bendL: -150, bendR: 150 },
  dead: { mouth: 'flat', L: { under: .5, lid: .7, pupil: .6 }, R: { under: .5, lid: .8, pupil: .6 }, ant: -2, cheeks: 0, handL: [-205, 210], handR: [205, 210], bendL: -8, bendR: 8 },
};
function mix(...os) { const r = { ...BASE, L: { ...EYE }, R: { ...EYE } }; for (const o of os) for (const k in (o || {})) { if (k === 'L' || k === 'R') r[k] = { ...r[k], ...o[k] }; else r[k] = o[k]; } return r; }
function bzik(...os) {
  const o = mix(...os), id = 'b' + (++_uid), sx = 1 + o.squash * .16, sy = 1 - o.squash * .16, a = o.ant;
  const body = 'M-196 44 C-208 -118 -118 -196 4 -194 C126 -192 206 -112 194 48 C186 152 112 190 0 190 C-114 190 -188 150 -196 44Z';
  const sh = o.shadow ? `<ellipse cx="0" cy="${254}" rx="${D(190 - o.lift * .25)}" ry="24" fill="${INK}" opacity="${D(.22 * o.shadow)}"/>` : '';
  return `<g transform="translate(${D(o.x)} ${D(o.y)}) scale(${o.s})" opacity="${o.alpha}">${sh}<g transform="translate(0 ${D(-o.lift + 190)}) rotate(${D(o.rot)}) scale(${D(sx * 100) / 100} ${D(sy * 100) / 100}) translate(0 -190)">
  ${o.back}${wing(-1, o.flap)}${wing(1, -o.flap)}
  ${a < 0 ? antenna(-72, -170, -138 + a * 62, -330 - a * 82, PINK) + antenna(74, -172, 128 - a * 66, -300 - a * 74, CYAN) : antenna(-72, -170, -138 - a * 14, -330 - a * 34, PINK) + antenna(74, -172, 128 + a * 16, -300 - a * 40, CYAN)}
  ${o.feet ? limb(-74, 170, -84, 236, 0, 34) + limb(74, 170, 88, 236, 0, 34) : ''}
  <clipPath id="${id}c"><path d="${body}"/></clipPath><path d="${body}" fill="${o.body || LIME}"/><g clip-path="url(#${id}c)"><path d="M-240 60 C-120 190 150 190 240 20 L240 260 L-240 260Z" fill="${LIME2}"/><ellipse cx="-96" cy="-150" rx="60" ry="22" fill="#fff" opacity=".55" transform="rotate(-28 -96 -150)"/>${o.cheeks ? `<ellipse cx="-142" cy="62" rx="34" ry="20" fill="${PINK}" opacity=".55"/><ellipse cx="150" cy="54" rx="34" ry="20" fill="${PINK}" opacity=".55"/>` : ''}</g>
  <path d="${body}" fill="none" stroke="${INK}" stroke-width="15"/>
  ${eye(-74, -48, 96, o.L, false, id + 'l')}${eye(88, -60, 78, o.R, true, id + 'r')}
  ${mouth(o.mouth, o.talk, id + 'm')}
  ${o.tears ? `<path d="M-128 48 q-22 44 0 58 q24 -14 0 -58Z M142 20 q-22 44 0 58 q24 -14 0 -58Z" fill="${CYAN}" stroke="${INK}" stroke-width="9"/>` : ''}
  ${o.sweat ? `<path d="M196 -150 q-28 46 0 62 q30 -16 0 -62Z" fill="${CYAN}" stroke="${INK}" stroke-width="9"/>` : ''}
  ${o.mid || ''}${limb(-184, 70, o.handL[0], o.handL[1], o.bendL)}${limb(184, 66, o.handR[0], o.handR[1], o.bendR)}${o.front}
  </g></g>`;
}
if (typeof window !== 'undefined') Object.assign(window, { bzik, MOODS, INK, LIME, LIME2, PINK, CYAN });
