#!/usr/bin/env python3
"""Close the open menu the way a reader expects, and freeze the page behind it.

Run from the repository root:  python3 scripts/build-nav-overlay.py
"""
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = "<!-- nav-overlay -->"
SCRIPT = MARK + """<script>(function(){
  var t=document.getElementById('navtoggle'); if(!t) return;
  function sync(){
    document.body.classList.toggle('nav-open',t.checked);
    if(t.checked){ window.scrollTo(0,0); }
  }
  t.addEventListener('change',sync); sync();
  document.addEventListener('keydown',function(e){ if(e.key==='Escape'&&t.checked){t.checked=false;sync();} });
  document.addEventListener('click',function(e){
    if(!t.checked) return;
    var nav=document.querySelector('.nav'); var btn=document.querySelector('.navbtn');
    if(nav&&nav.contains(e.target)) return;
    if(btn&&btn.contains(e.target)) return;
    t.checked=false; sync();
  },true);
})();</script>"""

touched = 0
existing = re.compile(re.escape(MARK) + r".*?</script>", re.S)
for p in glob.glob(os.path.join(ROOT, "**/index.html"), recursive=True):
    h = io.open(p, encoding="utf-8").read()
    if 'id="navtoggle"' not in h:
        continue
    if MARK in h:
        new = existing.sub(lambda m: SCRIPT, h, count=1)
    else:
        new = h.replace("</body>", SCRIPT + "\n</body>", 1)
    if new != h:
        io.open(p, "w", encoding="utf-8").write(new)
        touched += 1
print("pages with the overlay script:", touched)
