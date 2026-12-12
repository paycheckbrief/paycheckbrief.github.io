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


## When something is wrong on many pages

Look at what the pages share before looking at the pages.

Three defects in one evening proved it: the related-calculator block offered
US calculators in English at the bottom of every French and German page, the
breadcrumb named the country in English on every page whose language was not
English, and one truncation helper cut card descriptions, calculator cards and
rail labels mid-phrase. Each was one shared piece of the template, and each
showed up on hundreds of pages at once.

So: a defect on one page is a page problem; the same defect on ten pages is a
generator problem. Find the generator, fix it there, add the check that fails
the build if it comes back, and let the next build repair what the old one
wrote. Editing the pages by hand hides the generator and the defect returns.

## Rebasing before a push

Country agents push to `main` all day, so it moves while a review pass is
running. Fetch and rebase before running prepush, not after a rejected push:

    git fetch origin && git rebase origin/main
    sh scripts/prepush.sh

If the rebase brings in new pages, prepush regenerates their blocks, cards and
sitemap entries, so run it after the rebase rather than before.


## A page with no read date on its source is not published

Every page that carries a figure must name the document the figure came from
and the date that document was read, in the same block:

    IRS, Revenue Procedure 2025-32, irs.gov. Read 11 December 2026.

No read date means the page counts as unverified, and an unverified page does
not stay up. A source with a date on it is not proof that the arithmetic is
right either: the figure has to be recomputed from the document before the page
is called reviewed, and the recomputation belongs in the review, tranche by
tranche where there are tranches.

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
