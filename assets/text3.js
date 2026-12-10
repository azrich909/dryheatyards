/* Text 3 Pros: picks 3 well-rated pros that take texts and opens a ready-to-send text to each.
   Texts go from the homeowner's own phone straight to each business. Nothing is sent to this site. */
(function () {
  var C = window.T3 || {};
  var root = document.getElementById('t3');
  if (!root) return;
  var D = null, picks = [], i = 0, zip = '';
  function $(id) { return document.getElementById(id); }
  function T(s) { return s.split('-').map(function (w) { return w ? w[0].toUpperCase() + w.slice(1) : w; }).join(' '); }
  function E(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function ev(name, p) { try { if (window.gtag) window.gtag('event', name, p || {}); } catch (e) {} }
  var mob = /iPhone|Android.*Mobile/i.test(navigator.userAgent);
  var MSG = {
    'scorpion-control': "I'm seeing scorpions around my house in {c}. Could you give me a quote for scorpion treatment?",
    'pest-control': 'I need pest control at my home in {c}. Could you give me a quote?',
    'weed-control': 'I need weed control for my yard in {c}. Could you give me a quote?',
    'pools': 'I need pool service or repair at my home in {c}. Could you give me a quote?',
    'tree-service': 'I need tree or palm trimming at my home in {c}. Could you give me a quote?',
    'tree-services': 'I need tree work at my home in {c}. Could you give me a quote?',
    'tree-palm-trimming': 'I need tree or palm trimming at my home in {c}. Could you give me a quote?',
    'landscape-design': "I'm planning some landscaping at my home in {c}. Could you give me a quote?",
    'landscaping': "I'm planning some landscaping at my home in {c}. Could you give me a quote?",
    'maintenance': "I'm looking for regular yard maintenance at my home in {c}. Could you send me your pricing?",
    'lawn-care': "I'm looking for lawn care at my home in {c}. Could you send me your pricing?",
    'artificial-turf': "I'm interested in artificial turf for my yard in {c}. Could you give me a quote?",
    'pavers-hardscape': "I'd like to add pavers or a patio at my home in {c}. Could you give me a quote?",
    'patios-hardscaping': "I'd like to add a patio or hardscaping at my home in {c}. Could you give me a quote?",
    'irrigation': 'My sprinkler or drip system needs work at my home in {c}. Could you give me a quote?',
    'xeriscape': "I'd like to switch my yard to desert landscaping in {c}. Could you give me a quote?",
    'sod-installation': "I'd like new sod put in at my home in {c}. Could you give me a quote?",
    'drainage': 'I have a drainage or standing water problem in my yard in {c}. Could you give me a quote?',
    'outdoor-lighting': "I'd like outdoor lighting for my yard in {c}. Could you give me a quote?",
    'rock-yards': "I'm looking for landscape rock delivered to my home in {c}. Could you send me your prices and delivery cost?",
    'landscape-supply': "I'm looking for rock, mulch or soil delivered to my home in {c}. Could you send me your prices and delivery cost?",
    'snake-removal': 'I have a snake problem at my home in {c}. Could someone come out, and what would it cost?'
  };

  fetch(C.data).then(function (r) { return r.json(); }).then(function (d) {
    D = d;
    var svc = $('t3svc');
    D.cats.forEach(function (c) { var o = document.createElement('option'); o.value = c[0]; o.textContent = c[1]; svc.appendChild(o); });
    var dl = $('t3cl');
    D.cities.forEach(function (c) { var o = document.createElement('option'); o.value = T(c); dl.appendChild(o); });
    $('t3find').disabled = false;
  });

  function cityIdx() {
    var v = $('t3loc').value.trim(); zip = '';
    if (/^\d{5}$/.test(v)) { zip = v; return D.zips && D.zips[v] !== undefined ? D.zips[v] : -1; }
    var s = v.toLowerCase().replace(/,?\s*(az|tx|arizona|texas)$/, '').trim().replace(/\s+/g, '-');
    return D.cities.indexOf(s);
  }
  function score(r) { return r[7] * 1000 + r[4] * Math.log(r[5] + 1); }

  var LS = '', LC = '';
  $('t3find').onclick = function () {
    if (!D) return;
    var ci = cityIdx(), k = D.cats.findIndex(function (c) { return c[0] === $('t3svc').value; });
    if (ci < 0) { alert(C.zips ? 'Pick a city from the list, or a 5-digit ZIP we cover.' : 'Pick a city from the list.'); return; }
    var a = D.rows.filter(function (r) { return r[0] === k && r[1] === ci; }).sort(function (x, y) { return score(y) - score(x); });
    picks = a.slice(0, 3); i = 0;
    var cityName = T(D.cities[ci]), svcName = D.cats[k][1];
    if (!picks.length) { alert('No ' + svcName.toLowerCase() + ' pros that take texts in ' + cityName + ' yet. Try a nearby city.'); return; }
    $('t3rt').textContent = 'Your ' + picks.length + (picks.length === 1 ? ' pro' : ' pros') + ' in ' + cityName;
    $('t3rs').textContent = picks.length < 3 ? 'Only ' + picks.length + ' ' + svcName.toLowerCase() + ' pro' + (picks.length === 1 ? '' : 's') + ' here take' + (picks.length === 1 ? 's' : '') + ' texts so far.' : 'Best-rated ' + svcName.toLowerCase() + ' pros here who take texts.';
    $('t3list').innerHTML = picks.map(function (r, n) {
      return '<div class="t3pro"><div class="t3num">' + (n + 1) + '</div><div><b>' + E(r[2]) + (r[7] ? ' <span class="t3pill t3feat">Featured</span>' : '') + '</b><span class="t3meta">' + (r[4] ? '★ ' + r[4].toFixed(1) + (r[5] ? ' (' + r[5].toLocaleString() + ' Google reviews)' : '') : '') + (r[6] ? ' · ' + E(r[6]) : '') + '</span><span class="t3pill">Takes texts</span></div></div>';
    }).join('');
    var nm = $('t3nm').value.trim();
    var where = cityName + (zip ? ' (' + zip + ')' : '');
    var line = (MSG[D.cats[k][0]] || 'I need ' + svcName.toLowerCase() + ' at my home in {c}. Could you send me a quote?').replace('{c}', where);
    $('t3msg').value = 'Hi, I found you on ' + C.brand + '. ' + line + (nm ? ' — ' + nm : '');
    $('t3r').hidden = false; $('t3dk').hidden = true; upd();
    ev('text3_find', { service: D.cats[k][0], city: D.cities[ci], count: picks.length });
    LS = D.cats[k][0]; LC = D.cities[ci];
    picks.forEach(function (r, n) { ev('text3_shown', { pro: String(r[2]).slice(0, 95), service: D.cats[k][0], city: D.cities[ci], slot: n + 1 }); });
    $('t3r').scrollIntoView({ behavior: 'smooth', block: 'start' });
  };

  function upd() {
    var l = $('t3sl'), st = $('t3st');
    if (!mob) { l.textContent = 'Show their numbers'; st.textContent = 'On a phone, this button opens each text ready to send.'; return; }
    if (i >= picks.length) { l.textContent = 'All ' + picks.length + ' texted ✓'; st.textContent = 'Replies come back to your phone by text. Good luck with the project!'; return; }
    l.textContent = i === 0 ? 'Text ' + (picks.length === 1 ? 'this pro' : 'all ' + picks.length) : 'Next: text pro ' + (i + 1) + ' of ' + picks.length;
    st.textContent = i ? 'Sent ' + i + ' of ' + picks.length + '. Tap again for the next one.' : 'Opens your texting app, one pro at a time.';
  }

  $('t3send').onclick = function () {
    if (!picks.length) return;
    var body = encodeURIComponent($('t3msg').value);
    if (!mob) {
      $('t3dk').hidden = false;
      $('t3dk').innerHTML = '<b>Text this message from your phone to:</b><br>' + picks.map(function (r) { var t = r[3]; return E(r[2]) + ' — <a href="tel:' + t + '">(' + t.slice(0, 3) + ') ' + t.slice(3, 6) + '-' + t.slice(6) + '</a>'; }).join('<br>');
      ev('text3_desktop', { count: picks.length });
      picks.forEach(function (r) { ev('text3_numbers', { pro: String(r[2]).slice(0, 95), service: LS, city: LC }); });
      return;
    }
    if (i >= picks.length) return;
    ev('text3_send', { n: i + 1, of: picks.length, pro: String(picks[i][2]).slice(0, 95), service: LS, city: LC });
    location.href = 'sms:+1' + picks[i][3] + '?&body=' + body;
    i++; setTimeout(upd, 700);
  };
})();
