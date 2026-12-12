"""Apply tools/site_dates.json to every page, then report date strings it does not manage.
Run from the repo root: python3 tools/stamp_dates.py [--dry]"""
import re, glob, json, sys, collections
C = json.load(open('tools/site_dates.json'))
D = r'(?:Oct|Nov|Dec)(?:ember|ober)? \d{1,2}, 2026'
LC, MON, ROC = C['license_check'], C['license_check_month'], C['roc_list_date']
RULES = [  # (pattern, replacement) — license-check stamps only
    (rf'(✓ License checked ){D}', rf'\g<1>{LC}'),
    (rf'(active Arizona Department of Agriculture license \(checked ){D}', rf'\g<1>{LC}'),
    (rf'(checked with the Arizona Department of Agriculture on ){D}', rf'\g<1>{LC}'),
    (rf'(category 3 \(Ornamental &amp; Turf\) license, checked ){D}', rf'\g<1>{LC}'),
    (rf'(category 1 license \(structural pest control\), checked ){D}', rf'\g<1>{LC}'),
    (rf'(category 2A license too\. Checked ){D}', rf'\g<1>{LC}'),
    (rf'(Registrar of Contractors posting list dated ){D}', rf'\g<1>{ROC}'),
    (rf'(Registrar of Contractors license \(list dated ){D}', rf'\g<1>{ROC}'),
    (rf'(ROC posting list dated ){D}', rf'\g<1>{ROC}'),
    (rf'(on the ROC suspended/revoked list \(){D}', rf'\g<1>{ROC}'),
    (r'(checked against the Arizona Registrar of Contractors list in )(?:October|November|December) 2026', rf'\g<1>{MON}'),
    (rf'(Licenses checked <b>){D}', rf'\g<1>{LC}'),
    (rf'(Industrial (?:&amp;|&) Institutional\) license, checked ){D}', rf'\g<1>{LC}'),
    (rf'(Current Active Contractor Licenses</i> list \(most recent file: ){D}', rf'\g<1>{ROC}'),
    (rf'(\(ROC\) license on the posting list dated ){D}', rf'\g<1>{ROC}'),
    (rf'(ROC active-license list \(){D}', rf'\g<1>{ROC}'),
]
dry = '--dry' in sys.argv
changed = 0; hits = collections.Counter(); left = collections.Counter()
for f in glob.glob('**/*.html', recursive=True):
    s = open(f, encoding='utf-8').read(); o = s
    for i, (p, r) in enumerate(RULES):
        s, n = re.subn(p, r, s); hits[i] += n
    if s != o:
        changed += 1
        if not dry: open(f, 'w', encoding='utf-8').write(s)
    for m in re.finditer(rf'{D}|(?:October|November|December) 2026', s):
        pre = re.sub(r'<[^>]*$|.*>', '', s[max(0, m.start()-60):m.start()])
        left[(m.group(0), re.sub(r'\s+', ' ', pre)[-45:])] += 1
print(f'pages changed: {changed}', dict(hits))
print('Hardcoded dates this script does NOT manage (review by hand):')
for (d, ctx), n in left.most_common():
    if d in (LC, ROC, MON): continue
    print(f'  {n:5d}  {d:16s} ...{ctx}')
