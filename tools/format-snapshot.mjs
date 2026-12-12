#!/usr/bin/env node
// format-snapshot: pull candidate "handles" and "covers" values out of text pasted from a
// business's own website or its email reply. Prints each candidate next to the exact sentence
// it came from. Anything the text does not say outright comes back as null. It never adds
// anything that is not in the pasted text, and it publishes nothing: you copy the values you
// approve into the snapshot data file by hand.
//
// Usage:
//   node tools/format-snapshot.mjs reply.txt          (scripts/format-snapshot.mjs on Texas Yard Guide)
//   pbpaste | node scripts/format-snapshot.mjs
//   node scripts/format-snapshot.mjs --site az|tx --places "Anthem,North Peoria" reply.txt
//   add --json for machine-readable output only
import { readFileSync, existsSync, readdirSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2);
const flag = (name) => { const i = args.indexOf(name); if (i === -1) return null; const v = args[i + 1]; args.splice(i, 2); return v; };
const jsonOnly = args.includes('--json'); if (jsonOnly) args.splice(args.indexOf('--json'), 1);
const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const site = flag('--site') || (existsSync(resolve(root, 'build.mjs')) ? 'tx' : 'az');
const extraPlaces = (flag('--places') || '').split(',').map((s) => s.trim()).filter(Boolean);
const text = args[0] ? readFileSync(args[0], 'utf8') : readFileSync(0, 'utf8');

// Known place names for this site, so we only pick up real place names that appear in the text.
async function placeNames() {
  const names = new Set(extraPlaces);
  if (site === 'tx' && existsSync(resolve(root, 'data/areas.mjs'))) {
    const { areas } = await import(resolve(root, 'data/areas.mjs'));
    for (const a of areas) names.add(a.name);
  } else if (existsSync(resolve(root, 'landscapers'))) {
    for (const d of readdirSync(resolve(root, 'landscapers'), { withFileTypes: true })) {
      if (d.isDirectory()) names.add(d.name.split('-').map((w) => w[0].toUpperCase() + w.slice(1)).join(' '));
    }
  }
  return [...names].filter((n) => n.length > 2).sort((a, b) => b.length - a.length);
}

// Service phrases we look for. Only phrases actually present in the text are returned,
// spelled exactly as the business wrote them.
const SERVICE_TERMS = [
  'pre-emergent', 'post-emergent', 'drainage repair', 'pool equipment repair', 'irrigation maintenance', 'weed control', 'weed removal', 'weed spraying', 'lawn mowing', 'mowing', 'edging',
  'lawn care', 'fertilization', 'fertilizing', 'aeration', 'overseeding', 'sod installation', 'sod', 'artificial turf',
  'synthetic turf', 'drip irrigation', 'drip system', 'irrigation repair', 'irrigation installation', 'sprinkler repair',
  'sprinkler installation', 'irrigation', 'sprinklers', 'drainage', 'french drain', 'landscape design', 'landscape installation',
  'xeriscape', 'xeriscaping', 'rock installation', 'decomposed granite', 'pavers', 'flagstone', 'retaining walls', 'retaining wall',
  'hardscaping', 'hardscape', 'outdoor lighting', 'landscape lighting', 'tree trimming', 'tree removal', 'tree pruning',
  'palm trimming', 'stump grinding', 'shrub trimming', 'hedge trimming', 'yard cleanup', 'cleanups', 'mulch', 'mulching',
  'pool cleaning', 'pool service', 'pool repair', 'pool remodeling', 'pool resurfacing', 'pool construction', 'pool building',
  'scorpion control', 'termite treatment', 'termite control', 'pest control', 'mosquito control', 'rodent control',
  'fire ant treatment', 'fire ant control', 'snake removal', 'wildlife removal', 'gopher control', 'bee removal',
];

const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const sentences = text.replace(/\r/g, '').split(/(?<=[.!?])\s+|\n+/).map((s) => s.trim()).filter(Boolean);
const zipRe = site === 'tx' ? /\b(7[5-9]\d{3}|885\d{2})\b/g : /\b(8[56]\d{3})\b/g;
const dirWords = '(?:North|South|East|West|Central|Northwest|Northeast|Southwest|Southeast|Old Town|Downtown)';

const places = await placeNames();
const found = { handles: [], covers: [] };
const seen = { handles: new Set(), covers: new Set() };
const add = (key, value, source) => {
  const k = value.toLowerCase();
  if (seen[key].has(k)) return;
  seen[key].add(k);
  found[key].push({ value, source });
};

for (const s of sentences) {
  // Longest terms first, and skip a shorter term already inside a longer one we matched.
  const hits = [];
  for (const t of [...SERVICE_TERMS].sort((a, b) => b.length - a.length)) {
    const m = s.match(new RegExp(`\\b${esc(t)}\\b`, 'i'));
    if (m && !hits.some((h) => h.toLowerCase().includes(m[0].toLowerCase()))) hits.push(m[0]);
  }
  for (const h of hits) add('handles', h, s);
  for (const z of s.matchAll(zipRe)) add('covers', z[1], s);
  for (const p of places) {
    const m = s.match(new RegExp(`\\b(${dirWords}\\s+)?${esc(p)}\\b`, 'i'));
    if (m) add('covers', m[0].replace(/\s+/g, ' '), s);
  }
}

const result = {
  site: site === 'tx' ? 'Texas Yard Guide' : 'Dry Heat Yards',
  handles: found.handles.length ? found.handles : null,
  covers: found.covers.length ? found.covers : null,
  jobMinimum: null, // never filled in by this tool; add only if the business states one and we decide to show it
};

if (jsonOnly) {
  console.log(JSON.stringify(result, null, 2));
} else {
  console.log(`Candidates for ${result.site} (pick at most 4 per line; check each against its source):\n`);
  for (const key of ['handles', 'covers']) {
    console.log(`${key}:`);
    if (!result[key]) console.log('  null  (nothing stated outright in the pasted text)');
    else for (const { value, source } of result[key]) console.log(`  - ${value}\n      source: "${source}"`);
    console.log('');
  }
  console.log('JSON:');
  console.log(JSON.stringify({ handles: result.handles && result.handles.map((x) => x.value), covers: result.covers && result.covers.map((x) => x.value) }));
}
