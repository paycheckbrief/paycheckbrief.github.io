/* Country and kind filter for the country pages, the group pages and
   /calculators/all/.
   Reads data-c / data-cat off the cards and list items, which
   scripts/build-page-filters.py writes from the manifest, and writes the
   reader's choice into the URL so a filtered view can be linked. */
(function () {
  var scope = document.querySelector('main') || document.body;
  var ITEM = 'a.card[data-c], li[data-c]';
  var items = [].slice.call(scope.querySelectorAll(ITEM)).filter(function (el) {
    return !el.closest('.nav');
  });
  if (items.length < 3) return;

  var counts = {}, tset = {};
  items.forEach(function (el) {
    var c = el.getAttribute('data-c');
    counts[c] = (counts[c] || 0) + 1;
    (el.getAttribute('data-cat') || '').split(/\s+/).forEach(function (t) { if (t) tset[t] = 1; });
  });
  var countries = Object.keys(counts).sort(function (a, b) { return counts[b] - counts[a]; });
  var topics = Object.keys(tset);
  var TNAME = {salary: 'Salary & net pay', tax: 'Taxes', time: 'Hours, dates & time', loans: 'Loans & mortgage',
    retirement: 'Retirement & benefits', savings: 'Interest & savings', fees: 'Fees & platform costs', health: 'Health & pregnancy'};
  var country = 'all', topic = 'all', term = '';

  var panel = document.createElement('div');
  panel.className = 'pagefilter';
  var html = '<div class="pf-row"><input type="search" id="pfq" aria-label="Search this page" placeholder="Search these ' + items.length + '"></div>';
  if (countries.length > 1) {
    html += '<div class="pf-row pf-chips" role="group" aria-label="Country">' +
      '<button type="button" class="chipbtn is-on" data-c="all">All</button>' +
      countries.map(function (c) {
        var label = c === 'General' ? 'Everywhere' : c;
        return '<button type="button" class="chipbtn" data-c="' + c.replace(/"/g, '&quot;') + '">' + label + '</button>';
      }).join('') + '</div>' +
      (countries.indexOf('General') > -1 ? '<p class="pf-hint">Everywhere means the calculator is not tied to one country\u2019s rules.</p>' : '');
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

  // climb to the block that holds the whole list, but never past the page
  // title: the filter belongs under the heading, not above it.
  var anchor = items[0].parentElement;
  while (anchor && anchor.parentElement && anchor.parentElement !== scope &&
         !anchor.parentElement.querySelector('h1') &&
         anchor.parentElement.querySelectorAll(ITEM).length === items.length) {
    anchor = anchor.parentElement;
  }
  var host = (anchor && anchor.parentElement) || scope;
  var before = anchor || scope.firstChild;
  // if the block we found also holds the intro text, go one level in so the
  // filter lands under the lede rather than above it
  if (anchor && anchor !== items[0].parentElement) {
    var child = anchor.firstElementChild;
    while (child && child.querySelectorAll(ITEM).length === 0) child = child.nextElementSibling;
    if (child && child !== anchor) { host = anchor; before = child; }
  }
  host.insertBefore(panel, before);
  // the filter belongs under the intro text, whatever the page nesting is
  var lede = scope.querySelector('.lede');
  if (lede && (lede.compareDocumentPosition(panel) & Node.DOCUMENT_POSITION_PRECEDING)) {
    lede.parentNode.insertBefore(panel, lede.nextSibling);
  }
  // and above the first group heading, not inside the first group
  var prev = panel.previousElementSibling;
  if (prev && /^H[1-4]$/.test(prev.tagName)) prev.parentNode.insertBefore(panel, prev);

  var q = panel.querySelector('#pfq');
  var status = panel.querySelector('#pfstatus');
  var cbtns = [].slice.call(panel.querySelectorAll('.chipbtn[data-c]'));
  var tbtns = [].slice.call(panel.querySelectorAll('.chipbtn[data-t]'));

  function norm(x) {
    return (x || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }
  function blocks() {
    var seen = [], out = [];
    items.forEach(function (el) {
      var b = el.parentElement;
      if (b && seen.indexOf(b) < 0) { seen.push(b); out.push(b); }
    });
    return out;
  }
  function apply() {
    var n = 0;
    items.forEach(function (el) {
      // a calculator with no country of its own applies everywhere, so it has to
      // survive every country filter: compound interest does not stop at a border
      var c = el.getAttribute('data-c') || '';
      var okC = country === 'all' || c === country || c === '' || c === 'General';
      var cats = ' ' + (el.getAttribute('data-cat') || '') + ' ';
      var okT = topic === 'all' || cats.indexOf(' ' + topic + ' ') > -1;
      var okQ = !term || norm(el.textContent).indexOf(term) > -1;
      var vis = okC && okT && okQ;
      el.hidden = !vis;
      if (vis) n++;
    });
    blocks().forEach(function (box) {
      var kids = [].slice.call(box.querySelectorAll(ITEM));
      if (!kids.length) return;
      var shown = kids.filter(function (el) { return !el.hidden; }).length;
      box.hidden = !shown;
      // the heading that introduces a block can sit above a note paragraph, so
      // walk back to it and hide the whole head, not just the element next door
      var between = [], walk = box.previousElementSibling, head = null;
      while (walk) {
        if (/^H[1-4]$/.test(walk.tagName)) { head = walk; break; }
        if (!/^(SCRIPT|STYLE|TEMPLATE)$/.test(walk.tagName)) between.push(walk);
        walk = walk.previousElementSibling;
      }
      between.forEach(function (el) { el.hidden = !shown; });
      if (head) {
        head.hidden = !shown;
        // and the count it prints has to be the count of what is on screen
        var cnt = head.querySelector('.card-count, .count');
        if (cnt) {
          if (!cnt.hasAttribute('data-n')) cnt.setAttribute('data-n', cnt.textContent);
          var orig = cnt.getAttribute('data-n');
          var bare = /^\s*\d+\s*$/.test(orig);
          cnt.textContent = bare ? String(shown) : (shown + (shown === 1 ? ' calculator' : ' calculators'));
        }
      }
    });
    var filtering = country !== 'all' || topic !== 'all' || !!term;
    status.hidden = !filtering;
    if (filtering) {
      var parts = [];
      if (country !== 'all') parts.push('in ' + (country === 'General' ? 'Everywhere' : country));
      if (topic !== 'all') parts.push('for ' + (TNAME[topic] || topic));
      if (term) parts.push('matching \u201c' + q.value.trim() + '\u201d');
      if (n) {
        status.textContent = n + ' of ' + items.length + ' calculators ' + parts.join(' ');
      } else {
        if (term) {
          status.textContent = 'No calculator matches \u201c' + q.value.trim() + '\u201d' +
            (topic !== 'all' ? ' in ' + (TNAME[topic] || topic) : '') +
            (country !== 'all' ? ' for ' + country : '') + '. ';
        } else {
          var miss = [];
          if (topic !== 'all') miss.push((TNAME[topic] || topic) + ' calculator');
          else miss.push('calculator');
          status.textContent = 'No ' + miss.join(' ') + (country !== 'all' ? ' for ' + country : '') + ' yet. ';
        }
        var rst = document.createElement('button');
        rst.type = 'button';
        rst.className = 'pf-reset';
        rst.textContent = 'Show all ' + items.length;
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
  if (pc) {
    var cb = cbtns.filter(function (b) { return b.getAttribute('data-c') === pc; })[0];
    if (cb) { cbtns.forEach(function (x) { x.classList.remove('is-on'); }); cb.classList.add('is-on'); country = pc; }
  }
  if (pt) {
    var tb = tbtns.filter(function (b) { return b.getAttribute('data-t') === pt; })[0];
    if (tb) { tbtns.forEach(function (x) { x.classList.remove('is-on'); }); tb.classList.add('is-on'); topic = pt; }
  }
  if (pq) { q.value = pq; term = norm(pq.trim()); }
  if (pc || pt || pq) apply();
})();
