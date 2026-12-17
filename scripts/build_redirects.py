#!/usr/bin/env python3
"""Generate one static redirect page per path in data/redirect-map.json.

GitHub Pages has no server-side redirects, so each old URL gets its own
index.html with a matching canonical, a 0s meta refresh and a JS replace.
"""
import html
import json
import os

MAP = 'data/redirect-map.json'

TPL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Paycheck Brief has moved to paycheckbrief.com</title>
<link rel="canonical" href="{target}">
<meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace({target_js} + location.search + location.hash);</script>
<style>body{{background:#0a0c0d;color:#e9eff1;font:16px/1.6 system-ui,sans-serif;margin:0;display:grid;place-items:center;min-height:100vh;text-align:center;padding:24px}}a{{color:#c9f24d}}</style>
</head>
<body>
<p>Paycheck Brief lives at <a href="{target}">{label}</a>. Taking you there now.</p>
</body>
</html>
"""

NOT_FOUND = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Page not found - Paycheck Brief lives at paycheckbrief.com</title>
<meta name="robots" content="noindex, follow">
<style>body{background:#0a0c0d;color:#e9eff1;font:16px/1.6 system-ui,sans-serif;margin:0;display:grid;place-items:center;min-height:100vh;text-align:center;padding:24px}a{color:#c9f24d}ul{list-style:none;padding:0}</style>
</head>
<body>
<div>
<p>Paycheck Brief now lives at <a href="https://paycheckbrief.com/">paycheckbrief.com</a>.</p>
<p>This old address has no page at this path. Start from one of these:</p>
<ul>
<li><a href="https://paycheckbrief.com/">Homepage</a></li>
<li><a href="https://paycheckbrief.com/calculators/">All calculators</a></li>
<li><a href="https://paycheckbrief.com/property-tax/">Property tax by state</a></li>
<li><a href="https://paycheckbrief.com/cost-of-living/">Cost of living</a></li>
</ul>
</div>
<script>
(function () {
  var target = 'https://paycheckbrief.com' + location.pathname + location.search + location.hash;
  fetch(target, { method: 'HEAD' }).then(function (r) {
    if (r && r.ok) { location.replace(target); }
  }).catch(function () {});
})();
</script>
</body>
</html>
"""


def main():
    with open(MAP, encoding='utf-8') as fh:
        paths = json.load(fh)['paths']
    made = 0
    for path, target in paths.items():
        rel = path.strip('/')
        directory = rel if rel else '.'
        os.makedirs(directory, exist_ok=True)
        with open(os.path.join(directory, 'index.html'), 'w', encoding='utf-8') as fh:
            fh.write(TPL.format(
                target=target,
                target_js=json.dumps(target),
                label=html.escape(target.replace('https://', '')),
            ))
        made += 1
    with open('404.html', 'w', encoding='utf-8') as fh:
        fh.write(NOT_FOUND)
    print('wrote %d redirect pages' % made)


if __name__ == '__main__':
    main()
