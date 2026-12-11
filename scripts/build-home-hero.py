#!/usr/bin/env python3
"""Put the paycheck calculator on the home page, so the first screen can be used.

Run from the repository root:  python3 scripts/build-home-hero.py

The maths is not rewritten here. The widget and the engine are read out of
paycheck-calculator/index.html, which stays the one copy of the calculator.
This script moves them into the hero of index.html, between the markers below,
keeps the three fields a first visit needs (pay, how often, state) and folds
the rest into "More options", and puts the engine scripts before </body>.

Re-running changes nothing.
"""
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = "paycheck-calculator/index.html"
HOME = "index.html"
WIDGET_ID = 'id="paycheck-calculator-widget"'
HERO_START = "<!-- hero:start -->"
HERO_END = "<!-- hero:end -->"
SCRIPTS_START = "<!-- hero-engine:start -->"
SCRIPTS_END = "<!-- hero-engine:end -->"
KEEP = ('id="calc-amount"', 'id="calc-freq"', 'id="calc-state"')


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


def write(rel, text):
    io.open(os.path.join(ROOT, rel), "w", encoding="utf-8").write(text)


def children(html, open_tag):
    """The top-level <div> children of the block that starts at open_tag."""
    start = html.find(open_tag)
    if start < 0:
        raise SystemExit("missing " + open_tag)
    i = start + len(open_tag)
    out = []
    depth = 1
    seg_start = None
    for m in re.finditer(r"<(/?)div\b[^>]*>", html[i:]):
        if m.group(1) == "":
            if depth == 1:
                seg_start = i + m.start()
            depth += 1
        else:
            depth -= 1
            if depth == 1 and seg_start is not None:
                out.append(html[seg_start:i + m.end()])
                seg_start = None
            elif depth == 0:
                return out, i + m.end()
    raise SystemExit("unbalanced block at " + open_tag)


src = read(SRC)
pos = src.find(WIDGET_ID)
if pos < 0:
    raise SystemExit("no calculator widget on " + SRC)
widget = src[src.rfind("<div", 0, pos):]
depth = 0
for m in re.finditer(r"<(/?)div\b[^>]*>", widget):
    depth += 1 if m.group(1) == "" else -1
    if depth == 0:
        widget = widget[:m.end()]
        break

# three fields on the first screen, the rest folded away
fields, end = children(widget, '<div class="calc-grid">')
keep = [f for f in fields if any(k in f for k in KEEP)]
more = [f for f in fields if f not in keep]
if len(keep) != 3:
    raise SystemExit("expected 3 first-screen fields, found %d" % len(keep))
newgrid = ('<div class="calc-grid">\n' + "".join(keep) + '</div>\n'
           '<details class="calc-more"><summary>More options: health premium, tax year, filing status, children</summary>\n'
           '<div class="calc-grid">\n' + "".join(more) + '</div>\n</details>')
widget = widget.replace(widget[widget.find('<div class="calc-grid">'):end], newgrid, 1)

scripts = re.findall(r"<script\b[^>]*>.*?</script>", src, re.S)
engine = [s for s in scripts if "var Y = {" in s]
guards = [s for s in scripts if "pb-validation" in s or "pb-max-guard" in s]
if len(engine) != 1:
    raise SystemExit("expected one engine script, found %d" % len(engine))
ext = re.findall(r'<script\b[^>]*src="(/assets/[^"]*)"[^>]*>\s*</script>', src)
ext_tags = "".join('<script src="%s"></script>\n' % u for u in ext)
engine_block = SCRIPTS_START + "\n" + ext_tags + "\n".join(engine + guards) + "\n" + SCRIPTS_END

hero = """__HERO_START__
<section class="hero hero-calc">
  <div class="wrap">
    <h1>What does your paycheck leave you?</h1>
    <p class="hero-line">Enter your pay, pick your state, press the button. Federal income tax, Social Security, Medicare and your state income tax on the 2026 rules.</p>
    <div class="hero-calcbox">
__WIDGET__
    </div>
    <form class="hero-search" action="https://paycheckbrief.github.io/calculators/" method="get" role="search">
      <label class="sr" for="heroq">Search calculators</label>
      <input id="heroq" name="q" type="search" placeholder="Search __TOTAL__ calculators" autocomplete="off">
      <button type="submit">Search</button>
    </form>
    <p class="hero-links">Or start from <a href="https://paycheckbrief.github.io/calculators/all/">all __TOTAL__ calculators</a>,
      <a href="https://paycheckbrief.github.io/calculators/mortgage-calculator/">the mortgage payment</a>,
      <a href="https://paycheckbrief.github.io/calculators/overtime-calculator/">overtime</a> or
      <a href="https://paycheckbrief.github.io/calculators/bmi-calculator/">BMI</a>.</p>
  </div>
</section>
__HERO_END__"""

home = read(HOME)
manifest = io.open(os.path.join(ROOT, "data/calculators.json"), encoding="utf-8").read()
total = re.search(r'"total":\s*(\d+)', manifest).group(1)
hero = (hero.replace("__HERO_START__", HERO_START).replace("__HERO_END__", HERO_END)
            .replace("__WIDGET__", widget).replace("__TOTAL__", total))

if HERO_START in home:
    home = re.sub(re.escape(HERO_START) + r".*?" + re.escape(HERO_END), lambda m: hero, home, count=1, flags=re.S)
else:
    m = re.search(r'<section class="hero">.*?</section>', home, re.S)
    if not m:
        raise SystemExit("no hero section on the home page")
    home = home[:m.start()] + hero + home[m.end():]

if SCRIPTS_START in home:
    home = re.sub(re.escape(SCRIPTS_START) + r".*?" + re.escape(SCRIPTS_END), lambda m: engine_block, home, count=1, flags=re.S)
else:
    home = home.replace("</body>", engine_block + "\n</body>", 1)

write(HOME, home)
print("hero: %d first-screen fields, %d folded, engine %d chars, %s calculators"
      % (len(keep), len(more), len(engine_block), total))
