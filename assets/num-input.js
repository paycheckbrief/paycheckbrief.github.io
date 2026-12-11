/* Money inputs: a comma is a decimal point.
   Browsers reject a comma typed into input[type=number], which silently drops
   the fraction for anyone using a comma decimal. This turns a typed or pasted
   comma into a point, and lets any decimal through. */
(function () {
  function fix(el) {
    if (!el || el.type !== 'number') return;
    el.setAttribute('step', 'any');
    el.setAttribute('lang', 'en');
  }
  [].slice.call(document.querySelectorAll('input[type=number]')).forEach(fix);
  document.addEventListener('keydown', function (e) {
    var el = e.target;
    if (!el || el.type !== 'number') return;
    if (e.key === ',' || e.key === '\u066b') {
      e.preventDefault();
      var s = el.value, i = el.selectionStart == null ? s.length : el.selectionStart;
      var j = el.selectionEnd == null ? i : el.selectionEnd;
      el.value = s.slice(0, i) + '.' + s.slice(j);
      el.setSelectionRange(i + 1, i + 1);
      el.dispatchEvent(new Event('input', { bubbles: true }));
    }
  }, true);
  document.addEventListener('input', function (e) {
    var el = e.target;
    if (!el || el.type !== 'number') return;
    if (el.value.indexOf(',') > -1) {
      el.value = el.value.replace(/,/g, '.');
      el.dispatchEvent(new Event('input', { bubbles: true }));
    }
  }, true);
})();
