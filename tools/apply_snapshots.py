#!/usr/bin/env python3
"""Write the optional "Handles:" / "Covers:" lines into listing cards from tools/snapshots.json.

Only entries with an "approved" date are used. Cards without an approved entry get nothing
(no label, no extra space), and any snapshot lines left over from a removed entry are taken out,
so running this again always matches the JSON. Text is HTML-escaped. At most 4 items per line and
120 characters per rendered line; whole items are dropped from the end rather than cut.

Run:  python3 tools/apply_snapshots.py [--dry] [--data path/to/snapshots.json]
"""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_ITEMS, MAX_CHARS = 4, 120
SNAP_RE = re.compile(r'<!--snap-->.*?<!--/snap-->', re.S)
CARD_RE = re.compile(r'<article class="card[^"]*"[^>]*>.*?</article>', re.S)


def clean(items):
    out, seen = [], set()
    for raw in items if isinstance(items, list) else []:
        if not isinstance(raw, (str, int)):
            continue
        s = re.sub(r'\s+', ' ', str(raw)).strip()
        if s and s.lower() not in seen:
            seen.add(s.lower())
            out.append(s)
        if len(out) == MAX_ITEMS:
            break
    return out


def fit(label, items):
    room = MAX_CHARS - len(label) - 2
    kept = []
    for it in items:
        if len(', '.join(kept + [it])) > room:
            break
        kept.append(it)
    if not kept and items:
        cut = re.sub(r'\s+\S*$', '', items[0][:room - 1]) or items[0][:room - 1]
        kept = [cut + '…']
    return ', '.join(kept)


def snap_html(entry):
    parts = []
    for key, label in (('handles', 'Handles'), ('covers', 'Covers')):
        items = clean(entry.get(key))
        if items:
            parts.append(f'<p class="snap"><b>{label}:</b> {html.escape(fit(label, items), quote=True)}</p>')
    return f'<!--snap-->{"".join(parts)}<!--/snap-->' if parts else ''


def main():
    args = sys.argv[1:]
    dry = '--dry' in args
    data_path = args[args.index('--data') + 1] if '--data' in args else os.path.join(ROOT, 'tools', 'snapshots.json')
    data = json.load(open(data_path)).get('listings', {})
    by_slug, by_name = {}, {}
    for slug, e in data.items():
        if not e.get('approved'):
            continue
        block = snap_html(e)
        if block:
            by_slug[slug] = block
            if e.get('name'):
                by_name[e['name']] = block

    changed = cards = 0
    for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        if '/node_modules/' in f or '/.git/' in f:
            continue
        s = open(f, encoding='utf-8').read()
        if '<article class="card' not in s:
            continue

        def fix(m):
            nonlocal cards
            card = SNAP_RE.sub('', m.group(0))
            slug = re.search(r'/company/([a-z0-9-]+)/', card)
            name = re.search(r'data-co="([^"]+)"', card)
            block = (by_slug.get(slug.group(1)) if slug else None) or (by_name.get(html.unescape(name.group(1))) if name else None)
            if not block:
                return card
            cards += 1
            if '<p class="cardfoot">' in card:
                return card.replace('<p class="cardfoot">', block + '<p class="cardfoot">', 1)
            return re.sub(r'</div><div class="actions"', block + '</div><div class="actions"', card, count=1)

        new = CARD_RE.sub(fix, s)
        if new != s:
            changed += 1
            if not dry:
                open(f, 'w', encoding='utf-8').write(new)
    print(f"{len(by_slug)} approved snapshot(s); {cards} card(s) filled; {changed} file(s) {'would change' if dry else 'changed'}")


if __name__ == '__main__':
    main()
