# Maintaining this site

Everything on the site is generated or checked by a script in `scripts/`. Nothing
in a page should be edited when a script owns it, and nothing is pushed until
`sh scripts/prepush.sh` passes.

## Before every push

    sh scripts/prepush.sh

It regenerates every derived file in order (calculator index, topic hubs, country
sources, index cards, page filters, asset hashes, sitemap) and then runs the
checks. It fails on any problem, and a failed check is never bypassed.

Three rules that came out of the pages themselves:

- The top menu is rebuilt by `scripts/build-nav-top.py`, and it must run **first**
  in the nav chain, before `build-nav-expats.py`, `build-nav-countries.py` and
  `build-nav-icons.py`. It writes the menu from `data/calculators.json`, so the
  count in the search box and in "All N calculators" moves with the manifest;
  the three scripts after it put back the expat row, the flags and the section
  icons, which nav-top does not know about. Run nav-top last and the icons go.
- `scripts/fix-byline.py` takes the reading time out of the byline (the study's
  rule: writer, date in words, the document checked against). The builder
  scripts still write it, so it is stripped after them rather than fixed in
  thirty templates.
- `scripts/check-masthead.py` fails if any page is missing the header, the menu,
  the search box or the brand link. Five New Zealand pages went live without a
  menu and every other check passed.

- Card attributes (`data-c`, `data-cat`) are written by `scripts/build-page-filters.py`.
  It runs after the index rebuild in `prepush.sh`, so a rebuild cannot leave a group
  page without them. A page with no attributes has no filter at all.
- Asset URLs carry a content hash, stamped by `scripts/build-assets.py`. Add any new
  asset to its `ASSETS` list or browsers will keep the old file.

## Checks worth running on their own

    python3 scripts/check-figures.py           # every figure against its source
    python3 scripts/check-controls.py          # every select and input has a handler
    python3 scripts/check-filters.py           # no filter combination is empty by accident
    python3 scripts/check-card-text.py         # no card description ends mid-word
    python3 scripts/check-text-scars.py        # doubled words, doubled commas
    python3 scripts/check-working-lines.py     # a page's arithmetic reaches the figure it prints
    python3 scripts/check-table-columns.py     # salary tables add up across the row
    python3 scripts/check-compare-rows.py      # five-state tables: take-home and difference
    python3 scripts/build-sitemap.py           # sitemap matches the pages that exist
    python3 scripts/check-masthead.py          # every page has the header, the menu and the search box

The last four were written because faults of those shapes reached the live site.
Each one prints its count and exits non-zero on a problem.

## The calculator engine

State rules live in `assets/states.js` as one object per state, and the federal
engine is inline in each paycheck calculator page. Every state page carries the
same federal code, so a change to the federal side is a change to every page.

`assets/compare-states.js` does not re-implement either: it drives the page's own
form, reads the figures the page prints, and restores the reader's selection, so a
comparison can never disagree with the calculator above it.

## House rules the checks enforce

- Whole dollars, rounded half up, never cents beside whole dollars.
- Take-home is derived from the rounded deductions, so the column adds.
- A page that explains its own arithmetic must arrive at the figure it prints.
- Withholding is what the state's withholding document says, not what the annual
  return charges; where they differ, the page says which one it uses.
- No page links to a page that does not exist.

## Reviewing an article before it goes up

    python3 scripts/review-article.py <path/to/index.html>

It prints every external link with its HTTP status, the sources block and how
many links it carries, the tables on the page, every currency figure with the
sentence it sits in, and the writing-style measurements. It does not verify
figures: that means opening the document the article names and reading the
number for the right year.

Two traps it cannot see. A 403 or 503 from a government site is usually a bot
wall, not a dead link — check it in a real browser before calling it dead. And
the style checker counts the English word "you", so on a Dutch, German or
French page that measure is meaningless; count the local pronoun instead.
