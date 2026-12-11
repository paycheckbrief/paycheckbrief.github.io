/* Country and kind filter for the country pages and the group pages.
   Reads data-c / data-cat off the cards, which scripts/build-page-filters.py
   writes from the manifest. Writes its choice into the URL. */
(function () {
  var scope = document.querySelector('main') || document.body;
  var cards = [].slice.call(scope.querySelectorAll('a.card[data-c]')).filter(function (c) {
    return !c.closest('.nav');
  });
  if (cards.length < 3) return;
  var counts = {};
  cards.forEach(function (c) {
    counts[c.getAttribute('data-c')] = (counts[c.getAttribute('data-c')] || 0) + 1;
  });
  var countries = Object.keys(counts).sort(function (a, b) { return counts[b] - counts[a]; });
  var tset = {};
  cards.forEach(function (c) {
    (c.getAttribute('data-cat') || '').split(/\s+/).forEach(function (t) { if (t) tset[t] = 1; });
  });
  var topics = Object.keys(tset);
  var TNAME = {salary: 'Salary & net pay', tax: 'Taxes', time: 'Hours, dates & time', loans: 'Loans & mortgage',
    retirement: 'Retirement & benefits', savings: 'Interest & savings', fees: 'Fees & platform costs', health: 'Health & pregnancy'};
  var country = 'all', topic = 'all', term = '';

  var panel = document.createElement('div');
  panel.className = 'pagefilter';
  var html = '<div class="pf-row"><input type="search" id="pfq" aria-label="Search this page" placeholder="Search these ' + cards.length + '"></div>';
  if (countries.length > 1) {
    html += '<div class="pf-row pf-chips" role="group" aria-label="Country">' +
      '<button type="button" class="chipbtn is-on" data-c="all">All</button>' +
      countries.map(function (c) {
        return '<button type="button" class="chipbtn" data-c="' + c.replace(/"/g, '&quot;') + '">' + c + '</button>';
      }).join('') + '</div>';
  }
  if (topics.length > 1) {
    html += '<div class="pf-row pf-chips" role="group" aria-label="Kind">' +
      '<button type="button" class="chipbtn is-on" data-t="all">All kinds</button>' +
      topics.map(function (t) {
        return '<button type="button" class="chipbtn" data-t="' + t + '">' + (TNAME[t] || t) + '</button>';
      }).join('') + '</div>';
  }
  html += '<p class="pf-status" id="pfstatus" hidden></p>';
  panel.innerHTML = html;
  var anchor = cards[0].parentElement;
  while (anchor && anchor.parentElement && anchor.parentElement !== scope &&
         anchor.parentElement.querySelectorAll('a.card').length === cards.length) {
    anchor = anchor.parentElement;
  }
  var host = (anchor && anchor.parentElement) || scope;
  host.insertBefore(panel, anchor || scope.firstChild);

  var q = panel.querySelector('#pfq');
  var status = panel.querySelector('#pfstatus');
  var cbtns = [].slice.call(panel.querySelectorAll('.chipbtn[data-c]'));
  var tbtns = [].slice.call(panel.querySelectorAll('.chipbtn[data-t]'));

  function norm(x) {
    return (x || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }
  function apply() {
    var n = 0;
    cards.forEach(function (c) {
      var okC = country === 'all' || c.getAttribute('data-c') === country;
      var cats = ' ' + (c.getAttribute('data-cat') || '') + ' ';
      var okT = topic === 'all' || cats.indexOf(' ' + topic + ' ') > -1;
      var okQ = !term || norm(c.textContent).indexOf(term) > -1;
      var vis = okC && okT && okQ;
      c.hidden = !vis;
      if (vis) n++;
    });
    [].slice.call(panel.parentElement.querySelectorAll('.grid, ul')).forEach(function (box) {
      if (!box.querySelector('a.card')) return;
      var any = [].slice.call(box.querySelectorAll('a.card')).some(function (c) { return !c.hidden; });
      box.hidden = !any;
      var prev = box.previousElementSibling;
      if (prev && /^H[23]$/.test(prev.tagName)) prev.hidden = !any;
    });
    var filtering = country !== 'all' || topic !== 'all' || !!term;
    status.hidden = !filtering;
    if (filtering) {
      var parts = [];
      if (country !== 'all') parts.push('in ' + country);
      if (topic !== 'all') parts.push('for ' + (TNAME[topic] || topic));
      if (term) parts.push('matching \u201c' + q.value.trim() + '\u201d');
      if (n) { status.textContent = n + ' of ' + cards.length + ' calculators ' + parts.join(' '); }
      else {
        status.textContent = 'Nothing here ' + parts.join(' ') + ' yet. ';
        var rst = document.createElement('button');
        rst.type = 'button'; rst.className = 'pf-reset'; rst.textContent = 'Show all ' + cards.length;
        rst.addEventListener('click', function () {
          country = 'all'; topic = 'all'; q.value = ''; term = '';
          cbtns.forEach(function (x) { x.classList.toggle('is-on', x.getAttribute('data-c') === 'all'); });
          tbtns.forEach(function (x) { x.classList.toggle('is-on', x.getAttribute('data-t') === 'all'); });
          apply();
        });
        status.appendChild(rst);
      }
    }
    var p = new URLSearchParams(location.search);
    if (country !== 'all') p.set('c', country); else p.delete('c');
    if (topic !== 'all') p.set('t', topic); else p.delete('t');
    if (term) p.set('q', q.value.trim()); else p.delete('q');
    var qs = p.toString();
    try { history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + (location.hash || '')); } catch (e) {}
  }
  cbtns.forEach(function (b) {
    b.addEventListener('click', function () {
      cbtns.forEach(function (x) { x.classList.remove('is-on'); });
      b.classList.add('is-on'); country = b.getAttribute('data-c'); apply();
    });
  });
  tbtns.forEach(function (b) {
    b.addEventListener('click', function () {
      tbtns.forEach(function (x) { x.classList.remove('is-on'); });
      b.classList.add('is-on'); topic = b.getAttribute('data-t'); apply();
    });
  });
  q.addEventListener('input', function () { term = norm(q.value.trim()); apply(); });

  var sp = new URLSearchParams(location.search);
  var pc = sp.get('c'), pt = sp.get('t'), pq = sp.get('q');
  if (pc) { var cb = cbtns.filter(function (b) { return b.getAttribute('data-c') === pc; })[0]; if (cb) { cbtns.forEach(function (x) { x.classList.remove('is-on'); }); cb.classList.add('is-on'); country = pc; } }
  if (pt) { var tb = tbtns.filter(function (b) { return b.getAttribute('data-t') === pt; })[0]; if (tb) { tbtns.forEach(function (x) { x.classList.remove('is-on'); }); tb.classList.add('is-on'); topic = pt; } }
  if (pq) { q.value = pq; term = norm(pq.trim()); }
  if (pc || pt || pq) apply();
})();
