/* The MENU label stopped toggling the checkbox: a click on the label did
   nothing at all on a phone. Rather than depend on the label's default
   forwarding, the state is set here and the default is cancelled, so one tap
   is one toggle. */
(function () {
  var box = document.getElementById('navtoggle');
  var label = document.querySelector('label.navbtn');
  if (!box || !label) return;
  function sync() {
    document.body.classList.toggle('nav-open', box.checked);
    if (box.checked) window.scrollTo(0, 0);
  }
  label.addEventListener('click', function (e) {
    e.preventDefault();
    box.checked = !box.checked;
    sync();
  });
  box.addEventListener('change', sync);
  sync();
})();
