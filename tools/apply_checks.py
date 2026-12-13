#!/usr/bin/env python3
"""Add a 'What we checked' box to every company page, built only from the facts already on that page
(ROC license, ROC discipline check, Arizona registration, Google rating, listing check date).
Things we do NOT check (insurance, workmanship) are listed too, so the box never over-claims.
Idempotent: the old box (between <!--chk--> markers) is removed and rewritten every run."""
import glob, html, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHK = re.compile(r'<!--chk-->.*?<!--/chk-->', re.S)
FACT = re.compile(r'<div class="fact"><span>([^<]+)</span><b>(.*?)</b></div>', re.S)
text = lambda h: html.unescape(re.sub(r'<[^>]+>', '', h)).strip()
e = html.escape

def row(ok, title, detail):
    mark = '<span class="ck-y" aria-label="Checked">✓</span>' if ok else '<span class="ck-n" aria-label="Not checked">–</span>'
    return f'<li class="{"y" if ok else "n"}">{mark}<div><b>{title}</b><small>{detail}</small></div></li>'

pages = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'company', '*', 'index.html'))):
    s = open(f, encoding='utf-8').read(); o = s
    s = CHK.sub('', s)
    i = s.find('<div class="facts">')
    if i < 0:
        continue
    facts = {k: v for k, v in FACT.findall(s[i:s.find('</main>', i)])}
    rows = []
    if 'ROC license' in facts:
        lic = text(facts['ROC license'])
        when = text(facts.get('License checked', '')).split('·')[0].strip()
        since = text(facts.get('Licensed since', ''))
        rows.append(row(True, 'Arizona contractor license (ROC)', e(f'{lic}, matched to the Registrar of Contractors license list' + (f', licensed since {since}' if since else '') + (f'. Checked {when}.' if when else '.'))))
        if 'ROC discipline' in facts:
            rows.append(row(True, 'No suspension or revocation', e(text(facts['ROC discipline']))))
    else:
        kind = text(facts.get('Type', 'This kind of work'))
        rows.append(row(False, 'Contractor license', e(f'{kind} is not license-checked on Dry Heat Yards. Confirm any license the job needs on the ROC website.')))
    if 'Registered in Arizona' in facts:
        rows.append(row(True, 'Arizona business registration', e(text(facts['Registered in Arizona']).split('·')[0].strip() + ', Arizona Corporation Commission records')))
    if 'Google rating' in facts:
        g = text(facts['Google rating'])
        m = re.search(r'(\d\.\d)\D+?\(([\d,]+) reviews\)', g); d = re.search(r'from Google, ([A-Z][a-z]+ \d{4})', g)
        if m:
            rows.append(row(True, 'Google rating', e(f'{m.group(1)} stars from {m.group(2)} reviews' + (f', as Google showed it in {d.group(1)}' if d else '') + '. Google collects these reviews, not us.')))
    if 'Listing checked' in facts:
        rows.append(row(True, 'Listing details', e(f'Public details on this listing checked {text(facts["Listing checked"])}.')))
    rows.append(row(False, 'Insurance', 'Not checked by us. Ask for a certificate of insurance before work starts.'))
    rows.append(row(False, 'Quality of work', 'We don\'t inspect jobs. Get written quotes and read recent reviews.'))
    box = ('<!--chk--><section class="checks" aria-labelledby="chk-h"><h2 id="chk-h">What we checked</h2><ul>' + ''.join(rows) +
           '</ul><p class="ck-note">Every business gets the same checks. Paying for a listing never changes them. '
           '<a href="../../how-we-verify/">How we check businesses</a></p></section><!--/chk-->')
    s = s[:i] + box + s[i:]
    if s != o:
        open(f, 'w', encoding='utf-8').write(s); pages += 1
print(f'{pages} company pages updated')
