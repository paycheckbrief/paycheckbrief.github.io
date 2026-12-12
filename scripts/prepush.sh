#!/bin/sh
# Everything that has to be true before a push, in the order it has to run.
#
#   sh scripts/prepush.sh
#
# It regenerates every derived file, sitemap included, and then fails on any
# check. Never revert sitemap.xml by hand: it is an output, not an input, and
# reverting it is how three new pages fell out of the map in one night.
set -e
cd "$(dirname "$0")/.."
for s in build-calc-index.py build-topics.py build-country-sources.py build-countries.py \
         build-onward.py build-hub-sources.py build-index-cards.py build-search.py \
         build-state-indexes.py build-nav-top.py build-nav-expats.py build-nav-icons.py build-breadcrumbs.py \
         build-input-steps.py build-page-filters.py build-header-search.py build-assets.py build-switzerland.py build-guides.py build-state-links.py build-home-meta.py build-footer-site-links.py build-sitemap.py build-related.py; do
  [ -f "scripts/$s" ] || continue
  python3 "scripts/$s" >/dev/null
done
python3 scripts/fix-card-text.py --fix >/dev/null
python3 scripts/fix-prose-patterns.py --fix >/dev/null
python3 scripts/fix-byline.py >/dev/null
python3 scripts/fix-byline-lang.py >/dev/null
python3 scripts/fix-counter.py >/dev/null
python3 scripts/check-counts.py
python3 scripts/check-sources-links.py
python3 scripts/check-card-text.py
python3 scripts/check-controls.py
python3 scripts/check-filters.py
python3 scripts/check-figures.py
python3 scripts/check-canada-figures.py
python3 scripts/check-masthead.py
python3 scripts/check-lang-literals.py
python3 scripts/build-review-list.py
python3 scripts/check-read-dates.py
