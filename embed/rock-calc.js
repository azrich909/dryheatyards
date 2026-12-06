/* Dry Heat Yards free rock calculator widget. https://dryheatyards.com/rock-calculator/embed/ */
(function () {
  var BASE = 'https://dryheatyards.com';
  var CSS = ':host{all:initial;display:block}' +
    '.w{font:15px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:#1d2420;background:#fff;border:1px solid #e6dccb;border-top:6px solid #ffd54f;border-radius:16px;padding:18px 18px 12px;box-shadow:0 6px 20px rgba(0,0,0,.08);max-width:560px;box-sizing:border-box}' +
    '.w *{box-sizing:border-box}' +
    'h3{margin:0 0 4px;font-size:1.15rem;color:#1f3b2d}.sub{margin:0 0 12px;font-size:.85rem;color:#6b5f52}' +
    '.sq{background:#fff7e0;border:2px dashed #e0a526;border-radius:12px;padding:10px 12px;margin:0 0 6px}.sq label{display:block;font-size:.88rem;margin:0 0 6px;color:#3a2f26}' +
    'input,select{font:inherit;padding:9px 11px;border:1px solid #d6cbb8;border-radius:10px;background:#fff;width:100%;min-width:0;color:#1d2420}' +
    '.or{text-align:center;margin:6px 0;font-size:.75rem;color:#675b4f;text-transform:uppercase;letter-spacing:.08em}' +
    '.g{display:grid;grid-template-columns:1fr 1fr;gap:10px}.g label{display:grid;gap:4px;font-weight:600;font-size:.85rem}' +
    '.o{display:grid;grid-template-columns:1fr 1.3fr 1fr;gap:8px;margin:14px 0 10px}.o div{background:#f6efe4;border-radius:12px;padding:9px 10px;text-align:center}' +
    '.o span{display:block;font-size:.74rem;color:#6b5f52}.o b{font-size:1.15rem}.o .big{background:#1f3b2d}.o .big span{color:#cfe3d6}.o .big b{color:#ffd54f;font-size:1.5rem}' +
    '.n{font-size:.75rem;color:#6b5f52;margin:0 0 8px}.f{font-size:.8rem;border-top:1px solid #eee3d3;padding-top:8px;margin:0}.f a{color:#a14a12;font-weight:700;text-decoration:none}.f a:hover{text-decoration:underline}' +
    '@media(max-width:420px){.g{grid-template-columns:1fr}.o{grid-template-columns:1fr 1fr}.o .big{grid-column:1/-1;order:-1}}';
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function mount(el) {
    if (el.getAttribute('data-dhy-done')) return;
    el.setAttribute('data-dhy-done', '1');
    var price = parseFloat(el.getAttribute('data-price')) || 60;
    var host = (location.hostname || 'unknown').replace(/^www\./, '');
    var utm = '?utm_source=' + encodeURIComponent(host) + '&utm_medium=widget&utm_campaign=rock_calc_embed';
    var root = el.attachShadow ? el.attachShadow({ mode: 'open' }) : el;
    root.innerHTML = '<style>' + CSS + '</style><div class="w">' +
      '<h3>Landscape rock calculator</h3><p class="sub">How many tons of rock or decomposed granite do you need?</p>' +
      '<div class="sq"><label for="s"><b>Know your total square feet?</b> Enter it here.</label><input id="s" type="number" inputmode="decimal" min="0" placeholder="e.g. 600"></div>' +
      '<div class="or">or measure it</div><div class="g">' +
      '<label>Length (feet)<input id="l" type="number" inputmode="decimal" min="0" value="30"></label>' +
      '<label>Width (feet)<input id="wd" type="number" inputmode="decimal" min="0" value="20"></label>' +
      '<label>Depth<select id="d"><option value="2" selected>2 inches (most yards)</option><option value="3">3 inches</option><option value="4">4 inches</option></select></label>' +
      '<label>Price per ton ($)<input id="p" type="number" inputmode="decimal" min="0" value="' + esc(price) + '"></label></div>' +
      '<div class="o" aria-live="polite"><div><span>Yard area</span><b id="a">600 sq ft</b></div><div class="big"><span>Order about</span><b id="t">6 tons</b></div><div><span>Rock cost</span><b id="c">$360</b></div></div>' +
      '<p class="n">About 1.4 tons per cubic yard plus 10% extra, rounded up to the nearest half ton. Delivery, tax and spreading are extra.</p>' +
      '<p class="f">Free calculator from <a href="' + BASE + '/rock-calculator/' + utm + '" target="_blank" rel="noopener">Dry Heat Yards</a> &middot; <a href="' + BASE + '/rock-yards/' + utm + '" target="_blank" rel="noopener">Arizona rock yards</a></p></div>';
    function E(i) { return root.querySelector('#' + i); }
    function g(i) { return parseFloat(E(i).value) || 0; }
    function f() {
      var sq = g('s'), a = sq > 0 ? sq : g('l') * g('wd'), t = a * g('d') / 12 / 27 * 1.4 * 1.1, r = Math.ceil(t * 2) / 2, p = g('p');
      E('l').parentNode.style.opacity = E('wd').parentNode.style.opacity = sq > 0 ? .45 : 1;
      E('a').textContent = Math.round(a).toLocaleString() + ' sq ft';
      E('t').textContent = (a > 0 ? r : 0) + (r == 1 ? ' ton' : ' tons');
      E('c').textContent = p > 0 && a > 0 ? '$' + Math.round(r * p).toLocaleString() : '–';
    }
    ['s', 'l', 'wd', 'd', 'p'].forEach(function (i) { E(i).addEventListener('input', f); E(i).addEventListener('change', f); });
    f();
  }
  function run() { var els = document.querySelectorAll('#dhy-rock-calc,.dhy-rock-calc'); for (var i = 0; i < els.length; i++) mount(els[i]); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
