/* Compare two states on the same salary, on the state paycheck pages.
   It does not re-implement the tax engine: it drives the page's own form,
   reads the result the page prints, and puts the two figures side by side. */
(function () {
  var form = document.getElementById('calc-amount');
  var freq = document.getElementById('calc-freq');
  var sel = document.getElementById('calc-state');
  var go = document.getElementById('calc-go');
  var host = document.getElementById('calc-out');
  if (!form || !sel || !go || !host) return;
  var calc = host.closest('.calc') || host.parentElement;

  function nameOf(opt) {
    return opt.text.split(' — ')[0].split('.')[0].trim();
  }
  var own = sel.value;
  var ownName = nameOf(sel.options[sel.selectedIndex]);

  /* With no salary typed above, the block would sit empty and a reader who
     changed the state would see nothing happen. So it runs both columns on a
     stated example instead, and says so under them. */
  var EXAMPLE = { amount: 5000, freq: 'monthly' };

  var box = document.createElement('section');
  box.className = 'cmp';
  box.innerHTML =
    '<h2 class="cmp-h">Compare with another state</h2>' +
    '<p class="cmp-sub">The same salary, run through both states\u2019 rules. The federal side is identical in both columns, so the gap is the state line.</p>' +
    '<div class="cmp-pick"><label for="cmp-state">Other state</label>' +
    '<select id="cmp-state"></select></div>' +
    '<div class="cmp-grid" aria-live="polite">' +
    '<div class="cmp-col" id="cmp-a"><h3></h3><dl></dl></div>' +
    '<div class="cmp-col" id="cmp-b"><h3></h3><dl></dl></div>' +
    '</div>' +
    '<p class="cmp-lead" id="cmp-lead"></p>' +
    '<p class="cmp-note" id="cmp-note" hidden></p>';

  var pick = box.querySelector('#cmp-state');
  [].slice.call(sel.options).forEach(function (o) {
    if (o.value === own) return;
    var t = document.createElement('option');
    t.value = o.value;
    t.textContent = nameOf(o);
    pick.appendChild(t);
  });
  var saved = (new URLSearchParams(location.search)).get('cmp');
  if (saved) {
    var hit = pick.querySelector('option[value="' + saved + '"]');
    if (!hit) {
      [].slice.call(pick.options).forEach(function (o) {
        var t = o.text.toLowerCase();
        if (!hit && (t === saved.toLowerCase() || t.indexOf(saved.toLowerCase() + '.') === 0)) hit = o;
      });
    }
    if (hit) pick.value = hit.value;
  }

  function runFor(state, example) {
    var prev = sel.value;
    var prevAmount = form.value;
    var prevFreq = freq ? freq.value : null;
    if (example) {
      form.value = String(example.amount);
      if (freq) { freq.value = example.freq; }
    }
    sel.value = state;
    sel.dispatchEvent(new Event('change', { bubbles: true }));
    go.click();
    var out = {
      tax: document.getElementById('o-state').textContent,
      net: document.getElementById('o-net').textContent,
      per: document.getElementById('o-period').textContent
    };
    sel.value = prev;
    sel.dispatchEvent(new Event('change', { bubbles: true }));
    if (example) {
      form.value = prevAmount;
      if (freq && prevFreq !== null) { freq.value = prevFreq; }
    }
    return out;
  }

  function money(n) {
    return (n < 0 ? '-$' : '$') + Math.round(Math.abs(n)).toLocaleString('en-US');
  }

  function num(text) {
    return parseFloat(String(text).replace(/[^0-9.-]/g, '')) || 0;
  }

  var busy = false;
  function render() {
    if (busy) return;
    busy = true;
    try { draw(); } finally { busy = false; }
  }

  function draw() {
    var other = pick.value;
    if (!other) return;
    var entered = parseFloat(String(form.value).replace(/[^0-9.-]/g, '')) || 0;
    var grid = box.querySelector('.cmp-grid');
    var leadEl = box.querySelector('#cmp-lead');
    var noteEl = box.querySelector('#cmp-note');
    var example = entered ? null : EXAMPLE;
    if (noteEl) {
      noteEl.hidden = !example;
      noteEl.textContent = example
        ? 'No salary entered above, so both columns use $5,000 a month, which is $60,000 a year. Enter a salary and they follow it.'
        : '';
    }
    grid.hidden = false;
    var a = runFor(own, example);
    var b = runFor(other, example);
    go.click();  // leave the page's own result showing again
    var aNet = num(a.net), bNet = num(b.net);
    var otherName = nameOf(pick.options[pick.selectedIndex]);

    function fill(el, name, r) {
      el.querySelector('h3').textContent = name;
      el.querySelector('dl').innerHTML =
        '<div><dt>State income tax</dt><dd>' + r.tax + '</dd></div>' +
        '<div><dt>Take-home, a year</dt><dd><strong>' + r.net + '</strong></dd></div>' +
        '<div><dt>Take-home, each paycheck</dt><dd>' + r.per + '</dd></div>';
    }
    fill(box.querySelector('#cmp-a'), ownName, a);
    fill(box.querySelector('#cmp-b'), otherName, b);

    var diff = aNet - bNet;
    var lead = box.querySelector('#cmp-lead');
    if (Math.abs(diff) < 1) {
      lead.textContent = ownName + ' and ' + otherName + ' leave the same take-home ' + (example ? 'on $60,000 a year.' : 'on this salary.');
    } else {
      var ahead = diff > 0 ? ownName : otherName;
      var behind = diff > 0 ? otherName : ownName;
      lead.textContent = ahead + ' is ahead by ' + money(Math.abs(diff)) + ' a year, or ' +
        money(Math.abs(diff) / 26) + ' every two weeks, ' + (example ? 'on $60,000 a year.' : 'on the salary entered above.');
    }
  }

  calc.parentNode.insertBefore(box, calc.nextSibling);
  pick.addEventListener('change', function () {
    var p = new URLSearchParams(location.search);
    p.set('cmp', pick.value);
    history.replaceState(null, '', location.pathname + '?' + p.toString());
    render();
  });
  ['calc-amount', 'calc-freq', 'calc-status', 'calc-kids', 'calc-year', 'calc-premium'].forEach(function (id) {
    var el = document.getElementById(id);
    if (el) { el.addEventListener('input', render); el.addEventListener('change', render); }
  });
  render();
})();
