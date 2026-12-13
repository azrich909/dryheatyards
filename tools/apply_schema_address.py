"""Fix Google rich-results errors on LocalBusiness markup (Ahrefs Site Audit, Dec 13 2026).

1. Company pages: top-level business with no "address" gets a PostalAddress built ONLY from
   the page's own areaServed city (e.g. "Peoria, AZ") -> locality + region AZ + country US.
   No street address is added or invented.
2. City list pages: ListItem entries whose "item" is a business with no address become plain
   ListItems (position + name), so Google stops expecting an address for them.
Idempotent: pages already fixed are left alone.
"""
import glob, json, re, sys

BIZ = {'HomeAndConstructionBusiness', 'GardenStore', 'LocalBusiness'}
pat = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
changed_files = 0; addr_added = 0; items_simplified = 0; skipped = []

def fix(d, f):
    global addr_added, items_simplified
    if isinstance(d, list):
        return any([fix(x, f) for x in d])
    if not isinstance(d, dict):
        return False
    hit = False
    if d.get('@type') in BIZ and 'address' not in d and '@context' in d:
        areas = d.get('areaServed') or []
        name = areas[0].get('name', '') if areas and isinstance(areas[0], dict) else ''
        m = re.match(r'^\s*(.+?),\s*AZ\s*$', name)
        if m:
            d['address'] = {'@type': 'PostalAddress', 'addressLocality': m.group(1), 'addressRegion': 'AZ', 'addressCountry': 'US'}
            addr_added += 1; hit = True
        else:
            skipped.append(f)
    if d.get('@type') == 'ItemList' and isinstance(d.get('itemListElement'), list):
        new = []
        for li in d['itemListElement']:
            it = li.get('item') if isinstance(li, dict) else None
            if isinstance(it, dict) and it.get('@type') in BIZ and 'address' not in it:
                nl = {'@type': 'ListItem', 'position': li.get('position'), 'name': it.get('name')}
                if it.get('url'):
                    nl['url'] = it['url']
                new.append(nl); items_simplified += 1; hit = True
            else:
                new.append(li)
        d['itemListElement'] = new
    for k, v in list(d.items()):
        if isinstance(v, (dict, list)) and k != 'itemListElement':
            hit = fix(v, f) or hit
    return hit

for f in sorted(glob.glob('**/index.html', recursive=True)):
    if f.startswith('tools/'):
        continue
    s = open(f, encoding='utf-8').read()
    out = []; last = 0; any_hit = False
    for m in pat.finditer(s):
        try:
            d = json.loads(m.group(2))
        except Exception:
            continue
        if fix(d, f):
            any_hit = True
            out.append(s[last:m.start(2)]); out.append(json.dumps(d, ensure_ascii=False)); last = m.end(2)
    if any_hit:
        out.append(s[last:])
        open(f, 'w', encoding='utf-8').write(''.join(out)); changed_files += 1

print(f'files changed {changed_files}, addresses added {addr_added}, list items simplified {items_simplified}, skipped {len(skipped)}')
if skipped:
    print('skipped (no city in areaServed):', sorted(set(skipped))[:20])
