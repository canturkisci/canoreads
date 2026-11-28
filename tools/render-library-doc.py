#!/usr/bin/env python3
"""Regenerate book-availability.md deterministically from library-availability.json.

The JSON is the source of truth; this script renders the master table plus the
three per-service detail sections. Used by the weekly refresh job.
Usage: render-library-doc.py [--date YYYY-MM-DD] [--bccls-date YYYY-MM-DD]
"""
import argparse, json

BASE = "/home/hatch/workspace/your_files"

def libby_cell(s, parens=False):
    st = s["status"]
    if st == "now":
        return "Available now"
    if st == "hold":
        w = s.get("wait")
        if not w:
            return "Hold"
        if parens:
            if w.startswith("~"):
                return f"Hold {w}"
            if w == "Available soon":
                return f'Hold ("{w}")'
            return f"Hold ({w})"
        return f"Hold {w}"
    return "Not held"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None)
    ap.add_argument("--bccls-date", default=None)
    a = ap.parse_args()
    data = json.load(open(f"{BASE}/library-availability.json", encoding="utf-8"))
    import datetime
    date = a.date or datetime.date.today().isoformat()
    bccls_date = a.bccls_date or date
    books = data["books"]
    n = len(books)

    L = []
    L.append(f"# Book availability map — Cano's {n}-book to-read list")
    L.append("")
    L.append("Built from live catalog checks. Availability changes; each section is dated.")
    L.append("")
    L.append("## Master table — one row per book (all services)")
    L.append("")
    L.append(f"Joined {date} from the three sweeps below. Libby/Hoopla: digital availability as checked; "
             "BCCLS: formats held with holds/total copies (never read \"0 holds / N\" as N available now).")
    L.append("")
    L.append("| # | Title | Author | Libby eBook | Libby Audio | Hoopla eBook | Hoopla Audio | BCCLS |")
    L.append("|---|-------|--------|-----------|-------------|--------------|--------------|-------|")
    for b in books:
        bc = b["bccls_formats"] if b["bccls_formats"] not in ("—", "") else "Not held"
        if b["bccls_copies"] and b["bccls_copies"] not in ("—", ""):
            bc += f" ({b['bccls_copies']})"
        vals = [str(b["num"]), b["title"], b["author"],
                libby_cell(b["libby_ebook"]).replace("Not held", "—"),
                libby_cell(b["libby_audio"]).replace("Not held", "—"),
                "Yes" if b["hoopla_ebook"]["status"] == "now" else "—",
                "Yes" if b["hoopla_audio"]["status"] == "now" else "—",
                bc]
        vals = [v.replace("|", "/") for v in vals]
        L.append("| " + " | ".join(vals) + " |")
    L.append("")

    L.append(f"## BCCLS (physical + OverDrive digital) — checked {bccls_date}")
    L.append("")
    L.append("Copies shown as holds/total per format. \"On shelf\" lists a few libraries; full lists were long.")
    L.append("")
    L.append("| # | Title | Author | Formats held | Copies | Notes |")
    L.append("|---|-------|--------|--------------|--------|-------|")
    for b in books:
        vals = [str(b["num"]), b["title"], b["author"],
                b["bccls_formats"], b["bccls_copies"], b["bccls_notes"]]
        vals = [v.replace("|", "/") for v in vals]
        L.append("| " + " | ".join(vals) + " |")
    L.append("")

    L.append(f"## Hoopla — full sweep checked {date} (titles 1–10 pilot 2026-09-27)")
    L.append("")
    L.append("Instant-borrow; \"Yes\" = shown as borrowable with a Borrow button (verified on title pages). "
             "Read-only; nothing borrowed. Exact-title matching via Advanced Search.")
    L.append("")
    L.append("| # | Title | Author | Ebook | Audiobook | Notes |")
    L.append("|---|-------|--------|-------|-----------|-------|")
    for b in books:
        vals = [str(b["num"]), b["title"], b["author"],
                "Yes" if b["hoopla_ebook"]["status"] == "now" else "No",
                "Yes" if b["hoopla_audio"]["status"] == "now" else "No",
                b["hoopla_notes"]]
        vals = [v.replace("|", "/") for v in vals]
        L.append("| " + " | ".join(vals) + " |")
    L.append("")
    he = sum(1 for b in books if b["hoopla_ebook"]["status"] == "now")
    ha = sum(1 for b in books if b["hoopla_audio"]["status"] == "now")
    L.append(f"**Hoopla totals: {he} of {n} ebooks borrowable; {ha} of {n} audiobooks borrowable.**")
    L.append("")

    L.append(f"## Libby (BCCLS library) — checked {date}")
    L.append("")
    L.append("Signed in as \"Canturk at BCCLS\". Strictly read-only; nothing borrowed, held, or requested. "
             "Per format: Available now / Hold (wait estimate) / Not held.")
    L.append("")
    L.append("| # | Title | Author | eBook | Audiobook | Notes |")
    L.append("|---|-------|--------|-------|-----------|-------|")
    for b in books:
        vals = [str(b["num"]), b["title"], b["author"],
                libby_cell(b["libby_ebook"], parens=True), libby_cell(b["libby_audio"], parens=True), b["libby_notes"]]
        vals = [v.replace("|", "/") for v in vals]
        L.append("| " + " | ".join(vals) + " |")
    L.append("")
    le = sum(1 for b in books if b["libby_ebook"]["status"] == "now")
    la = sum(1 for b in books if b["libby_audio"]["status"] == "now")
    L.append(f"**Libby totals: {le} of {n} ebooks available now; {la} of {n} audiobooks available now.**")
    L.append("")

    open(f"{BASE}/book-availability.md", "w", encoding="utf-8").write("\n".join(L))
    print(f"rendered {n} books, date={date}, bccls-date={bccls_date}")

if __name__ == "__main__":
    main()
