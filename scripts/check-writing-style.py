#!/usr/bin/env python3
"""Measure any page or text against the twelve writing rules.

    python3 scripts/check-writing-style.py <file.html | file.txt> [...]
    python3 scripts/check-writing-style.py --all
    python3 scripts/check-writing-style.py --text "some prose"

The rules and their ranges come from /downloads/writing-style-study-b5ccccc3.md,
section 4. Nothing here is a style opinion: each line prints the measured value
and whether it sits inside the range the study measured on the pages that work.

It reads HTML or plain text, so the same script can check an article, a script
for another channel, or a whole site.
"""
import glob
import io
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STRIP_BLOCK = re.compile(r'<(script|style|nav|header|footer|table|svg)[^>]*>.*?</\1>', re.S | re.I)
CALC = re.compile(r'<div class="calc".*?</div>\s*</div>', re.S)
CRUMBS = re.compile(r'<[a-z]+[^>]*class="[^"]*crumbs[^"]*"[^>]*>.*?</[a-z]+>', re.S)
# calculator boilerplate: the same note on every page, not article prose
NOTE = re.compile(r'<p class="calc-(note|warn)"[^>]*>.*?</p>', re.S)
# navigation and card text is not article prose: related lists, onward blocks and
# the card grids all carry sentences that would otherwise be measured as writing
CHROME = re.compile(r'<section class="related".*?</section>|<a class="card".*?</a>|'
                    r'<div class="list">.*?</div>|<div class="cards">.*?</div>|'
                    r'<p class="onward-next.*?</p>|<nav\b.*?</nav>|'
                    r'<table\b.*?</table>|<ul\b.*?</ul>|<ol\b.*?</ol>|'
                    r'<div class="author".*?</div>|<div class="share.*?</div>|<p class="share.*?</p>', re.S)
BYLINE = re.compile(r'<div class="byline">.*?</div>', re.S)
PARA = re.compile(r'<p[^>]*>(.*?)</p>', re.S)
HEAD = re.compile(r'<h([1-6])[^>]*>(.*?)</h\1>', re.S)
TAG = re.compile(r'<[^>]+>')
# a sentence ends at . ! ? followed by a capital, quote or dollar sign; never inside a
# decimal such as 12.3% or an amount such as 1,573.08
SENT_SPLIT = re.compile(r'(?<=[.!?])\s+(?=[A-Z“"\'$\u201c])')
MONEY = re.compile(r'\$[\d,]+')
CENTS = re.compile(r'\$\d[\d,]*\.\d{2}')
YOU = re.compile(r'\b(you|your|you\'re|yours)\b', re.I)
FIGURE = re.compile(r'\d[\d,]*(?:\.\d+)?')


def clean(s):
    s = TAG.sub(' ', s)
    s = (s.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&mdash;', '—')
         .replace('&rsquo;', "'").replace('&lsquo;', "'").replace('&ldquo;', '"')
         .replace('&rdquo;', '"').replace('&euro;', '€').replace('&pound;', '£').replace('&middot;', '·'))
    return re.sub(r'\s+', ' ', s).strip()


def prose_from_html(html):
    h = STRIP_BLOCK.sub(' ', html)
    h = CRUMBS.sub(' ', h)
    h = NOTE.sub(' ', h)
    h = CHROME.sub(' ', h)
    h = CALC.sub(' ', h)
    paras = [clean(p) for p in PARA.findall(h)]
    paras = [p for p in paras if len(p.split()) >= 4]
    return paras


def measure(paras):
    text = ' '.join(paras)
    words = text.split()
    n = len(words)
    sents = [s.strip() for s in SENT_SPLIT.split(text) if len(s.strip().split()) >= 2]
    slens = [len(s.split()) for s in sents]
    p_lens = [len(p.split()) for p in paras]
    out = {}
    out['words'] = n
    out['sentences'] = len(sents)
    out['mean_sent'] = round(statistics.mean(slens), 1) if slens else 0
    out['median_sent'] = round(statistics.median(slens), 1) if slens else 0
    out['pct_over_25'] = round(100 * sum(1 for x in slens if x > 25) / len(slens), 1) if slens else 0
    out['pct_under_10'] = round(100 * sum(1 for x in slens if x < 10) / len(slens), 1) if slens else 0
    out['you_per_1k'] = round(1000 * len(YOU.findall(text)) / n, 1) if n else 0
    out['pct_money_sent'] = round(100 * sum(1 for s in sents if MONEY.search(s)) / len(sents), 1) if sents else 0
    out['cents'] = len(CENTS.findall(text))
    out['mean_para'] = round(statistics.mean(p_lens), 1) if p_lens else 0
    out['max_para'] = max(p_lens) if p_lens else 0
    out['paras_over_60'] = sum(1 for x in p_lens if x > 60)
    if sents:
        first = sents[0]
        out['first_sent_words'] = len(first.split())
        out['first_sent_figures'] = len(FIGURE.findall(first))
        out['first_sent_names_reader'] = bool(YOU.search(first))
        head40 = ' '.join(words[:40])
        out['figures_first_40'] = len(MONEY.findall(head40)) + len(re.findall(r'\b\d+%', head40))
        out['cents_first_40'] = len(CENTS.findall(head40))
    else:
        out.update({'first_sent_words': 0, 'first_sent_figures': 0, 'first_sent_names_reader': False,
                    'figures_first_40': 0, 'cents_first_40': 0})
    return out


BYLINE_TEXT = re.compile(r'(?:Written by|By)\s+[A-Z][\w.\'-]+(?:\s+[A-Z][\w.\'-]+)?\s*[\u00b7|,\-]?\s*Updated\s+'
                          r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+'
                          r'\d{1,2},\s+\d{4}')


def byline_above(html):
    """Rule 1: byline and date above the first paragraph, date in words."""
    body = STRIP_BLOCK.sub(' ', CRUMBS.sub(' ', html))
    b = BYLINE.search(body) or BYLINE_TEXT.search(clean(body))
    # the first paragraph a reader meets: the lede where a page has one,
    # otherwise the first body paragraph of real length
    first_p = re.search(r'<p class="lede"[^>]*>', body)
    if not first_p:
        for m in PARA.finditer(body):
            if len(clean(m.group(1)).split()) >= 8:
                first_p = m
                break
    if not b:
        return False, 'no byline with a date in words'
    if not first_p:
        return False, 'no body paragraph'
    above = b.start() < first_p.start()
    return above, ('above the first paragraph' if above else 'below the first paragraph')


CHECKS = [
    ('first sentence words', 'first_sent_words', lambda v: v <= 25, '<= 25'),
    ('first sentence figures', 'first_sent_figures', lambda v: v < 3, '< 3'),
    ('mean sentence', 'mean_sent', lambda v: 17 <= v <= 20, '17 to 20'),
    ('median sentence', 'median_sent', lambda v: 15 <= v <= 18, '15 to 18'),
    ('% over 25 words', 'pct_over_25', lambda v: v <= 20, '<= 20'),
    ('% under 10 words', 'pct_under_10', lambda v: v >= 20, '>= 20'),
    ('paragraph mean', 'mean_para', lambda v: 25 <= v <= 45, '25 to 45'),
    ('paragraph max', 'max_para', lambda v: v <= 60, '<= 60'),
    ('you per 1,000', 'you_per_1k', lambda v: 25 <= v <= 60, '25 to 60'),
    ('% sentences with $', 'pct_money_sent', lambda v: v <= 20, '<= 20'),
    ('cents in prose', 'cents', lambda v: v == 0, '0'),
    ('figures in first 40 words', 'figures_first_40', lambda v: v <= 1, '<= 1'),
]


def check_one(path):
    html = io.open(path, encoding='utf-8').read()
    paras = prose_from_html(html)
    m = measure(paras)
    ok_byline, byline_note = byline_above(html)
    fails = [name for name, key, test, rng in CHECKS if not test(m[key])]
    if not ok_byline:
        fails.append('byline above first paragraph')
    return m, fails, byline_note


def article_pages():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith(('assets/', 'search/')) or rel == 'index.html':
            continue                      # the home page is not an article
        html = io.open(p, encoding='utf-8').read()
        if '<html' not in html:
            continue
        paras = prose_from_html(html)
        words = sum(len(x.split()) for x in paras)
        if words >= 400:                      # a page with real article prose
            out.append((rel, p))
    return out


def main(argv):
    if len(argv) > 1 and argv[1] == '--text':
        m = measure([argv[2]])
        for name, key, test, rng in CHECKS:
            print('%-28s %8s   want %-10s %s' % (name, m[key], rng, 'ok' if test(m[key]) else 'OUT'))
        return 0
    if len(argv) > 1 and argv[1] == '--all':
        pages = article_pages()
        counts = {name: 0 for name, _k, _t, _r in CHECKS}
        counts['byline above first paragraph'] = 0
        worst = []
        for rel, p in pages:
            m, fails, _n = check_one(p)
            for f in fails:
                counts[f] += 1
            worst.append((len(fails), rel))
        print('article pages measured: %d' % len(pages))
        for name, _k, _t, rng in CHECKS:
            print('  outside %-11s %-26s %d of %d' % (rng, name, counts[name], len(pages)))
        print('  outside        %-26s %d of %d' % ('byline above first paragraph',
                                                   counts['byline above first paragraph'], len(pages)))
        worst.sort(reverse=True)
        print('worst pages:')
        for n, rel in worst[:10]:
            print('  %2d measures out  %s' % (n, rel))
        return 0
    if len(argv) < 2:
        print(__doc__)
        return 2
    for path in argv[1:]:
        m, fails, note = check_one(path)
        print('== %s' % path)
        print('   words %d, sentences %d, byline: %s' % (m['words'], m['sentences'], note))
        for name, key, test, rng in CHECKS:
            print('   %-28s %8s   want %-10s %s' % (name, m[key], rng, 'ok' if test(m[key]) else 'OUT'))
        print('   outside: %s' % (', '.join(fails) if fails else 'nothing'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
