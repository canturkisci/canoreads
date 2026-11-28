# PAGE CONTRACT — Book Availability (artifact slug: `book-availability`)

Status: FROZEN. Approved by Cano 2026-10-03. Any change to this file needs Cano's explicit approval.
Golden copy: `~/workspace/your_files/library-versions/golden-2026-10-03.html`

## 1. What this page is
A static page rendering Cano's Goodreads Want to Read availability across Libby, Hoopla, and BCCLS.
The page renders EXCLUSIVELY from `~/workspace/your_files/library-availability.json`
(schema: `~/workspace/your_files/library-availability.schema.json`).

## 2. Pinned structure (do not add, remove, rename, or reorder)
1. `h1`: "What can I read tonight?"
2. Date stamp showing when availability was last checked (updates every refresh).
3. `h2`: "Ready in both formats" — shelf of books instantly available as both ebook and audiobook.
4. `h2`: "All N books" — the full grid/table, N = book count.
5. Search input, placeholder exactly: "Search title or author".
6. Sort control labeled "Sort books".
7. Filter set, exactly these values, no more, no less:
   `all`, `any`, `audio`, `bccls`, `both`, `ebook`, `hold`, `nodigital`.
8. Per-book card: cover image, title, author, per-service ebook/audiobook status icons.
9. Status semantics (exact):
   - Green / "now": borrowable immediately (Libby "Available now", Hoopla Borrow button shown).
   - Amber: hold/queue, always with the wait estimate when the service states one.
   - Gray / muted: not held by that service.
10. BCCLS caveat, exact wording, always visible near BCCLS data:
    "Hoopla "Now" means the title had a Borrow button. BCCLS is a catalog-holdings
    summary, not a promise that a copy is currently on the shelf; counts such as
    "0 holds / 32" describe demand and collection size. Availability changes."

## 3. Visual language (do not restyle)
Cover-forward cards, status icons with the now/hold/not-held color semantics above.
No new colors, fonts, sections, animations, or layout changes on refresh.

## 4. Allowed changes on a refresh (and ONLY these)
- The embedded dataset (values inside `library-availability.json`).
- The date stamp (set to the refresh date).
- The book count N (grows when Goodreads shelf gains titles).
- Cover image URLs (only when a better match is found for the same edition).

## 5. Forbidden on a refresh
Everything not listed in section 4: headings, copy, filters, icons, colors, layout,
section order, caveat wording, sort options. If the builder proposes any of these,
it is drift — reject it.

## 6. Drift check (runs after every refresh, before re-publish)
Fetch the page and verify ALL of:
- Date stamp == refresh date.
- Book count == `count` in the JSON.
- All 8 filter values present; no extra filters.
- h1/h2 headings byte-identical to section 2.
- BCCLS caveat byte-identical to section 2.
- No new top-level sections vs the golden copy.
Any failure = drift. Do NOT publish. Revert (section 7) and report.

## 7. Revert
Every refresh archives the prior dataset to `~/workspace/your_files/library-versions/YYYY-MM-DD.json`
AND the full rendered page to `~/workspace/your_files/library-versions/page-YYYY-MM-DD.html`
(self-contained export — the entire page, not just the data).
To revert: re-run the page update with the archived dataset, re-run the drift check,
re-publish, and report what happened. Cano can also ask for a revert explicitly at any time,
and any archived `page-*.html` can be opened directly as a standalone page.
Version pruning: never automatic. Once a year (first weekly run each October), list
version files older than 365 days and ASK Cano whether to delete them.
