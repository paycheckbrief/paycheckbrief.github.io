#!/usr/bin/env python3
"""Site-wide search: one index over every page, one search page, a box in every header.

Run from the repository root:  python3 scripts/build-search.py

Writes assets/search-index.json from the pages on disk, writes /search/, and
puts the header search box into every page between the search:start and
search:end markers. Re-running changes nothing.
"""
import glob
import io
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import pb_shell  # noqa: E402
from textutil import shorten

BASE = "https://paycheckbrief.github.io"
START = "<!-- search:start -->"
END = "<!-- search:end -->"
FORM = ('<form class="masthead-search" action="/search/" method="get" role="search">'
        '<input type="search" name="q" aria-label="Search the site" placeholder="Search">'
        '<button type="submit">Search</button></form>')

STATES = ["Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut",
          "Delaware", "District of Columbia", "Florida", "Georgia", "Hawaii", "Idaho", "Illinois",
          "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland",
          "Massachusetts", "Michigan", "Minnesota", "Mississippi", "Missouri", "Montana",
          "Nebraska", "Nevada", "New Hampshire", "New Jersey", "New Mexico", "New York",
          "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon", "Pennsylvania",
          "Rhode Island", "South Carolina", "South Dakota", "Tennessee", "Texas", "Utah",
          "Vermont", "Virginia", "Washington", "West Virginia", "Wisconsin", "Wyoming"]



CAT_GROUPS = {}


def load_groups():
    path = os.path.join(ROOT, "data/calculators.json")
    if not os.path.isfile(path):
        return
    data = json.load(io.open(path, encoding="utf-8"))
    for g in data.get("groups", []):
        for c in g.get("calculators", []):
            rel = c["url"].replace(BASE + "/", "").strip("/")
            CAT_GROUPS[rel + "/index.html"] = g["name"].replace("&amp;", "&")


SECTIONS = {
    "cost-of-living": "Cost of living", "property-tax": "Property tax", "income": "Income",
    "contact": "About", "privacy": "About", "editorial-policy": "About",
    "how-we-make-money": "About", "author": "About", "about": "About",
    "switzerland": "Countries", "expats": "Expats",
    "paycheck": "Guides", "budgeting-systems": "Guides", "fees-and-banks": "Guides",
    "debt": "Guides", "insurance": "Guides", "money-law": "Guides",
    "deductions-and-your-employer": "Guides", "insurance-and-paycheck": "Guides",
    "capital-gains": "Guides", "blog": "Guides", "guides": "Guides",
    "local-tax": "Local tax", "expats": "Expats", "about": "About", "author": "About",
    "countries": "Countries", "us": "United States", "search": "Search",
}


COUNTRY_DIRS = {"us", "uk", "de", "lu", "ch", "ie", "nl", "be", "fr", "es", "it", "pl",
                "sv", "dk", "no", "fi", "pt", "at"}


def category(rel):
    if rel == "index.html":
        return "Home"
    if rel in CAT_GROUPS:
        return CAT_GROUPS[rel]
    first = rel.split("/")[0]
    if first in COUNTRY_DIRS:
        return "Countries"
    if first == "calculators":
        return "Calculators"
    return SECTIONS.get(first, first.replace("-", " ").capitalize())


def clean(s):
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&amp;", "&").replace("&nbsp;", " ").replace("&#8217;", "'")
    return re.sub(r"\s+", " ", s).strip()


def meta(h, name):
    m = re.search(r'<meta name="%s" content="([^"]*)"' % name, h)
    return clean(m.group(1)) if m else ""


load_groups()
entries = []
for p in sorted(glob.glob(os.path.join(ROOT, "**/index.html"), recursive=True)):
    rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
    if rel.startswith("search/") or rel.startswith("assets/"):
        continue
    h = io.open(p, encoding="utf-8").read()
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    title = clean(t.group(1)) if t else ""
    head = clean(h1.group(1)) if h1 else ""
    url = BASE + "/" + (rel[:-len("index.html")] if rel != "index.html" else "")
    if not url.endswith("/"):
        url += "/"
    keywords = []
    path = rel.lower()
    for st in STATES:
        slug = st.lower().replace(" ", "-")
        if slug in path:
            keywords += [st, st + " tax", st + " paycheck"]
    if "paycheck" in path or "net-pay" in path or "take-home" in path:
        keywords += ["take home", "take-home", "net pay", "paycheck"]
    main = re.search(r"<main.*?</main>", h, re.S)
    text = clean(main.group(0) if main else h)[:6000].lower()
    entries.append({"c": category(rel), "u": url, "t": title.split(" — ")[0].split(" | ")[0][:90],
                    "h": head[:90], "d": shorten(meta(h, "description"), 180),
                    "k": " ".join(keywords), "x": text})

INDEX_JSON = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
io.open(os.path.join(ROOT, "assets/search-index.json"), "w", encoding="utf-8").write(INDEX_JSON)
INDEX_V = hashlib.md5(INDEX_JSON.encode("utf-8")).hexdigest()[:8]

body = """<section class="page">
  <div class="wrap">
    <h1>Search Paycheck Brief</h1>
    <p class="lede">Every calculator and every guide, searched together. Type a word, a state, or a phrase like take home.</p>
    <form class="hero-search" action="/search/" method="get" role="search">
      <label class="sr" for="q">Search</label>
      <input id="q" name="q" type="search" placeholder="Search %d pages" autocomplete="off" autofocus>
      <button type="submit">Search</button>
    </form>
    <div class="search-facets" id="facets" role="group" aria-label="Filter by category"></div>
    <p class="calc-note" id="count" aria-live="polite"></p>
    <div class="search-results" id="results"></div>
  </div>
</section>
<script>
(function(){
  var results=document.getElementById('results'), count=document.getElementById('count');
  var facets=document.getElementById('facets'), cat='All';
  var input=document.getElementById('q');
  var data=null;
  function norm(s){ return (s||'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim(); }
  function load(){
    if(data) return Promise.resolve(data);
    return fetch('/assets/search-index.json?v=__V__').then(function(r){return r.json();}).then(function(j){data=j;return j;});
  }
  function snippet(e,terms){
    var x=(e.x||'');
    for(var i=0;i<terms.length;i++){
      var at=x.indexOf(terms[i]);
      if(at>-1){ var a=Math.max(0,at-60); return (a>0?'\u2026':'')+x.slice(a,at+140).replace(/\s+/g,' ')+'\u2026'; }
    }
    return '';
  }
  function score(e,q,terms){
    var t=norm(e.t), h=norm(e.h), d=norm(e.d), k=norm(e.k), x=norm(e.x);
    var hay=t+' '+h+' '+d+' '+k+' '+x;
    var s=0;
    if(!terms.length) return 0;
    for(var i=0;i<terms.length;i++){
      var w=terms[i];
      if(t.indexOf(w)===0) s+=60;
      else if(t.indexOf(w)>-1) s+=40;
      else if(h.indexOf(w)>-1) s+=25;
      else if(k.indexOf(w)>-1) s+=18;
      else if(d.indexOf(w)>-1) s+=10;
      else if(x.indexOf(w)>-1) s+=5;
      else if(hay.indexOf(w)>-1) s+=6;
      else return 0;
    }
    // a page that contains the whole phrase, in order, beats one that merely
    // contains the words somewhere
    if(q.length>6 && (t.indexOf(q)>-1 || h.indexOf(q)>-1 || d.indexOf(q)>-1 || x.indexOf(q)>-1)) s+=80;
    return s + (q.length>3?2:0);
  }
  function buildFacets(list){
    var seen={};
    list.forEach(function(e){ if(e.c) seen[e.c]=(seen[e.c]||0)+1; });
    var names=['All'].concat(Object.keys(seen).sort());
    facets.innerHTML=names.map(function(n){
      var c=n==='All'?list.length:seen[n];
      return '<button type="button" class="facet'+(n===cat?' is-on':'')+'" data-cat="'+n+'">'+n+' <span>'+c+'</span></button>';
    }).join('');
    facets.querySelectorAll('button').forEach(function(b){
      b.addEventListener('click',function(){ cat=b.getAttribute('data-cat'); buildFacets(list); run(input.value); });
    });
  }
  function run(q){
    var query=norm(q);
    if(!query){
      results.innerHTML=''; count.textContent='';
      load().then(function(list){ if(!facets.dataset.built){ facets.dataset.built='1'; buildFacets(list); } });
      return;
    }
    var terms=query.split(' ').filter(Boolean);
    load().then(function(list){
      if(!facets.dataset.built){ facets.dataset.built='1'; buildFacets(list); }
      var hits=[];
      for(var i=0;i<list.length;i++){
        if(cat!=='All' && list[i].c!==cat) continue;
        var s=score(list[i],query,terms);
        if(s>0) hits.push([s,list[i]]);
      }
      hits.sort(function(a,b){return b[0]-a[0];});
      var top=hits.slice(0,20);
      count.textContent = hits.length ? (hits.length+' result'+(hits.length===1?'':'s')+' for \\u201c'+q+'\\u201d') : 'No page matches \\u201c'+q+'\\u201d. Try a shorter word, or a state name.';
      results.innerHTML = top.map(function(x){
        var e=x[1];
        var sn=snippet(e,terms);
        return '<a class="search-hit" href="'+e.u+'"><strong>'+e.t+'</strong><span>'+(e.c?'<b class="search-cat">'+e.c+'</b> ':'')+(e.d||e.h)+'</span>'+(sn?'<em class="search-where">'+sn+'</em>':'')+'</a>';
      }).join('');
    });
  }
  input.addEventListener('input',function(){ run(input.value); });
  var p=new URLSearchParams(location.search).get('q');
  if(p){ input.value=p; run(p); }
})();
</script>"""

page = pb_shell.shell("Search Paycheck Brief: every calculator and guide",
                      "Search every calculator and every guide on Paycheck Brief by the words you would use.",
                      BASE + "/search/",
                      [("Home", BASE + "/"), ("Search", None)],
                      body.replace("__V__", INDEX_V) % len(entries))
os.makedirs(os.path.join(ROOT, "search"), exist_ok=True)
io.open(os.path.join(ROOT, "search/index.html"), "w", encoding="utf-8").write(page)

added = 0
for p in glob.glob(os.path.join(ROOT, "**/index.html"), recursive=True):
    h = io.open(p, encoding="utf-8").read()
    if START in h:
        h = re.sub(re.escape(START) + r".*?" + re.escape(END), START + FORM + END, h, flags=re.S)
    elif 'class="masthead"' in h:
        h = re.sub(r'(<header class="masthead">.*?<a class="brand"[^>]*>.*?</a>)',
                   lambda m: m.group(1) + START + FORM + END, h, count=1, flags=re.S)
        added += 1
    else:
        continue
    io.open(p, "w", encoding="utf-8").write(h)

print("index entries: %d, search boxes added: %d" % (len(entries), added))
