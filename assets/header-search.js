/* The header search boxes should do what the page can already do.
   On a page that has a live filter, typing in the header filters the page in
   place instead of doing nothing until Enter. On a page without one, the box
   says plainly that it searches the site, because that is all it does. */
(function () {
  var target = document.getElementById('calcq') ||
    document.querySelector('.pagefilter input[type=search]');
  var forms = [].slice.call(document.querySelectorAll('form[action="/search/"]'));
  if (!forms.length) return;

  if (!target) {
    forms.forEach(function (f) {
      var i = f.querySelector('input[name=q]');
      if (i && /calculators and guides/i.test(i.placeholder || '')) {
        i.placeholder = 'Search the site';
        i.setAttribute('aria-label', 'Search the site');
      }
    });
    return;
  }

  forms.forEach(function (f) {
    var i = f.querySelector('input[name=q]');
    if (!i) return;
    // the header box now searches what the page can search, and says so
    if (target.placeholder) i.placeholder = target.placeholder;
    i.addEventListener('input', function () {
      target.value = i.value;
      target.dispatchEvent(new Event('input', { bubbles: true }));
    });
    i.addEventListener('focus', function () {
      if (i.value !== target.value) {
        i.value = target.value;
      }
    });
  });
})();
