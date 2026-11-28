# canoreads

**What can I read tonight?** My Goodreads "Want to Read" shelf, checked against the three library services I actually use.

Live page: https://canturkisci.github.io/canoreads/

## What this is

One joined view of every book on my Goodreads Want to Read shelf, showing for each title whether it is borrowable now, on hold (and for how long), or not held — across:

- **Libby** (via BCCLS)
- **Hoopla** (via Ridgewood Public Library)
- **BCCLS catalog** (print and media holdings across the consortium)

## How it updates

An automated sweep runs every Monday at 04:00 ET: it diffs the Goodreads shelf, re-checks every title on all three services (read-only — it never borrows, holds, or requests anything), rebuilds the dataset, validates it against the schema, and publishes the new page here. Every weekly snapshot is archived and nothing is auto-deleted.

## Files

- `index.html` — the published page (self-contained; format frozen by `PAGE_CONTRACT.md`, data and date stamp are the only things that change week to week)
- `library-availability.json` — the dataset; the source of truth the page is rendered from
- `library-availability.schema.json` — the schema the dataset is validated against before every publish
- `book-availability.md` — the same availability data as a readable document
- `goodreads-to-read.md` — the shelf list the sweep starts from
- `library-joined-table.md` — one-row-per-book joined table across the three services
- `PAGE_CONTRACT.md` — the frozen page format contract
- `tools/` — the pipeline scripts (build the dataset, validate it, render the document)
- `versions/` — the archive: one JSON snapshot per weekly run, plus standalone HTML copies of published pages, including the approved golden page from 2026-10-03

## Notes

- Libby and Hoopla show digital availability at the time checked. Hoopla "Now" means the title had a Borrow button.
- BCCLS is a catalog-holdings summary, not a promise that a copy is currently on the shelf; counts such as "0 holds / 32" describe demand and collection size. Availability changes.
