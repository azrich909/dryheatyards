/* Dry Heat Yards: "Find pros near me" (Dec 10, 2026).
   Uses the phone's location only in the browser to list the 3 closest city pages.
   Nothing is stored or sent; GA gets only the matched city slug and service. */
(function () {
  var ROOT = (document.currentScript && document.currentScript.getAttribute('data-root')) || '/';
  // city slug -> [name, [lat, lng], ...more points for big or spread-out areas]
  var C = {
    'phoenix': ['Phoenix', [33.4484, -112.0740], [33.6800, -112.0800], [33.3300, -111.9800]],
    'peoria': ['Peoria', [33.5806, -112.2374], [33.7200, -112.2700]],
    'glendale': ['Glendale', [33.5387, -112.1860], [33.6300, -112.2000]],
    'surprise': ['Surprise', [33.6292, -112.3680], [33.6600, -112.4500]],
    'sun-city': ['Sun City', [33.5975, -112.2718]],
    'goodyear': ['Goodyear', [33.4353, -112.3582], [33.3300, -112.3900]],
    'avondale': ['Avondale', [33.4356, -112.3496]],
    'buckeye': ['Buckeye', [33.3703, -112.5838], [33.4300, -112.6400]],
    'scottsdale': ['Scottsdale', [33.4942, -111.9261], [33.6500, -111.9200]],
    'cave-creek': ['Cave Creek', [33.8333, -111.9507]],
    'fountain-hills': ['Fountain Hills', [33.6117, -111.7174]],
    'tempe': ['Tempe', [33.4255, -111.9400]],
    'mesa': ['Mesa', [33.4152, -111.8315], [33.4200, -111.6500]],
    'chandler': ['Chandler', [33.3062, -111.8413]],
    'gilbert': ['Gilbert', [33.3528, -111.7890], [33.2900, -111.7400]],
    'queen-creek': ['Queen Creek', [33.2487, -111.6343]],
    'san-tan-valley': ['San Tan Valley', [33.1700, -111.5700]],
    'tucson': ['Tucson', [32.2226, -110.9747], [32.3400, -111.0100]],
    'yuma': ['Yuma', [32.6927, -114.6277]],
    'flagstaff': ['Flagstaff', [35.1983, -111.6513]],
    'prescott': ['Prescott', [34.5400, -112.4685]],
    'sedona': ['Sedona', [34.8697, -111.7610]],
    'western-arizona': ['Western Arizona', [34.4839, -114.3225], [35.1894, -114.0530], [35.1478, -114.5683]]
  };
  var NOPEST = { flagstaff: 1, prescott: 1, sedona: 1 };
  var OWN = { 'weed-control': 1, 'scorpion-control': 1, 'pest-control': 1, 'pools': 1, 'rock-yards': 1, 'nurseries': 1 };
  var LABEL = { 'weed-control': 'weed control', 'scorpion-control': 'scorpion control', 'pest-control': 'pest control', 'pools': 'pool', 'rock-yards': 'rock yards', 'nurseries': 'nurseries' };

  function miles(a, b, c, d) {
    var r = Math.PI / 180, x = (d - b) * r * Math.cos((a + c) / 2 * r), y = (c - a) * r;
    return 3959 * Math.sqrt(x * x + y * y);
  }
  function ev(n, p) { try { if (window.gtag) window.gtag('event', n, p); } catch (e) {} }

  function mount(form, sel) {
    if (!form || form.getAttribute('data-nearme')) return;
    form.setAttribute('data-nearme', '1');
    var field = form.querySelector('input[type=search],input[name=q]');
    var holder = field ? field.closest('label') : null;
    var btn = document.createElement('button');
    btn.type = 'button'; btn.className = 'nmbtn';
    btn.style.cssText = 'display:inline-flex;align-items:center;gap:5px;background:none;border:0;padding:4px 0 0;margin:0;color:#a8521c;font:inherit;font-size:.9rem;font-weight:700;cursor:pointer;text-decoration:underline;text-underline-offset:2px';
    btn.innerHTML = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>Use my location';
    if (holder && holder.parentNode) { holder.insertAdjacentElement('beforeend', btn); } else { form.appendChild(btn); }
    btn.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); });
    var out = document.createElement('div');
    out.className = 'nmout'; out.setAttribute('aria-live', 'polite'); out.style.cssText = 'margin-top:10px;text-align:left';
    form.parentNode.insertBefore(out, form.nextSibling);


    function say(h) { out.innerHTML = '<div style="background:#fffcf6;border:1px solid #e3dacb;border-radius:10px;padding:12px 14px;color:#16301f">' + h + '</div>'; }

    btn.onclick = function () {
      
      if (!navigator.geolocation) { say('Your browser can\'t share a location. Enter your ZIP code or pick your city instead.'); return; }
      btn.disabled = true; say('Finding your closest cities…');
      navigator.geolocation.getCurrentPosition(function (pos) {
        btn.disabled = false;
        var la = pos.coords.latitude, lo = pos.coords.longitude;
        var svc = sel ? sel.value : '';
        var sec = OWN[svc] ? svc : 'landscapers';
        var list = [];
        for (var k in C) {
          if ((sec === 'scorpion-control' || sec === 'pest-control') && NOPEST[k]) continue;
          var best = 1e9;
          for (var i = 1; i < C[k].length; i++) best = Math.min(best, miles(la, lo, C[k][i][0], C[k][i][1]));
          list.push([best, k]);
        }
        list.sort(function (a, b) { return a[0] - b[0]; });
        if (list[0][0] > 75) {
          say('It looks like you\'re outside the areas we cover right now. <a href="' + ROOT + 'landscapers/">See all Arizona cities</a>.');
          ev('near_me', { result: 'outside', service: svc || 'any' });
          return;
        }
        var what = OWN[svc] ? LABEL[svc] + ' pros' : 'licensed landscapers';
        var links = list.slice(0, 3).filter(function (r, n) { return n === 0 || r[0] <= 35; }).map(function (r, n) {
          var m = Math.round(r[0]);
          return '<a href="' + ROOT + sec + '/' + r[1] + '/" style="display:inline-block;margin:6px 8px 0 0;padding:8px 14px;border-radius:8px;font-weight:700;text-decoration:none;' +
            (n ? 'background:#fff;color:#16301f;border:2px solid #1f3b2d' : 'background:#a8521c;color:#fff;border:2px solid #a8521c') + '">' +
            C[r[1]][0] + ' <span style="font-weight:400;opacity:.85">· ' + (m < 1 ? 'under 1' : m) + ' mi</span></a>';
        }).join('');
        say('<b>Closest to you:</b> ' + what + ' in<br>' + links + '<span style="display:block;font-size:.82rem;color:#6b665c;margin-top:8px">Distances are to the area we list, not to each business. Many pros serve nearby towns too. We don\'t store your location.</span>');
        ev('near_me', { result: 'found', city: list[0][1], service: svc || 'any' });
      }, function (err) {
        btn.disabled = false;
        say(err && err.code === 1 ? 'Location is turned off for this site. Enter your ZIP code or pick your city instead.' : 'We couldn\'t get your location. Enter your ZIP code or pick your city instead.');
        ev('near_me', { result: err && err.code === 1 ? 'denied' : 'error' });
      }, { enableHighAccuracy: false, timeout: 10000, maximumAge: 600000 });
    };
  }

  function init() {
    mount(document.querySelector('form.hp3-bar'), document.getElementById('hp2-svc'));
    mount(document.querySelector('form.srch'), document.getElementById('s'));
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
