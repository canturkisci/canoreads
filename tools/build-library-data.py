#!/usr/bin/env python3
"""Parse book-availability.md's three tables into a joined JSON dataset,
fetch cover art via Google Books API, and emit a joined markdown table."""
import json, re, time, urllib.parse, urllib.request

SRC = "/home/hatch/workspace/your_files/book-availability.md"
OUT_JSON = "/home/hatch/workspace/your_files/library-availability.json"
OUT_MD = "/home/hatch/workspace/your_files/library-joined-table.md"

def parse_table(section):
    rows = []
    for line in section.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        if re.match(r"^\|\s*#\s*\|", s):
            continue
        if re.match(r"^\|[\s\-|:]+\|$", s):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        rows.append(cells)
    return rows

def get_section(text, start_marker):
    i = text.find(start_marker)
    if i < 0:
        raise ValueError(f"section not found: {start_marker}")
    j = text.find("\n## ", i + 1)
    return text[i:j] if j > 0 else text[i:]

def norm_libby(cell):
    c = cell.strip()
    if c.lower().startswith("available now"):
        return {"status": "now", "wait": None}
    m = re.match(r"Hold\s*[—\-–]?\s*(.*)", c, re.I)
    if m or c.lower().startswith("hold"):
        wait = m.group(1).strip() if m else ""
        wait = wait.strip("()\"")
        return {"status": "hold", "wait": wait or None}
    return {"status": "no", "wait": None}

def norm_hoopla(cell):
    return {"status": "now" if cell.strip().lower() == "yes" else "no"}

def get_cover(title, author):
    params = urllib.parse.urlencode({"title": title, "author": author, "limit": 5})
    url = "https://openlibrary.org/search.json?" + params
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CanoX-librarian/1.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.load(r)
        for doc in data.get("docs", []):
            ci = doc.get("cover_i")
            if ci:
                return f"https://covers.openlibrary.org/b/id/{ci}-L.jpg"
    except Exception:
        pass
    return None

def main():
    text = open(SRC, encoding="utf-8").read()
    bccls = parse_table(get_section(text, "## BCCLS"))
    hoopla = parse_table(get_section(text, "## Hoopla"))
    libby = parse_table(get_section(text, "## Libby"))
    print(f"rows: bccls={len(bccls)} hoopla={len(hoopla)} libby={len(libby)}")
    assert len(bccls) == 86 and len(hoopla) == 86 and len(libby) == 86, "row count mismatch"

    by_num = {}
    for row in bccls:
        n = int(row[0])
        by_num[n] = {"num": n, "title": row[1], "author": row[2],
                     "bccls_formats": row[3], "bccls_copies": row[4], "bccls_notes": row[5]}
    for row in hoopla:
        n = int(row[0])
        by_num[n]["hoopla_ebook"] = norm_hoopla(row[3])
        by_num[n]["hoopla_audio"] = norm_hoopla(row[4])
        by_num[n]["hoopla_notes"] = row[5]
    for row in libby:
        n = int(row[0])
        by_num[n]["libby_ebook"] = norm_libby(row[3])
        by_num[n]["libby_audio"] = norm_libby(row[4])
        by_num[n]["libby_notes"] = row[5]

    books = []
    for n in range(1, 87):
        b = by_num[n]
        cover = get_cover(b["title"], b["author"])
        time.sleep(0.6)
        ol_fallback = ("https://covers.openlibrary.org/b/title/"
                       + urllib.parse.quote(b["title"]) + "-L.jpg")
        b["cover"] = cover
        b["cover_fallback"] = ol_fallback
        books.append(b)
        if n % 10 == 0:
            print(f"covers: {n}/86, hits={sum(1 for x in books if x['cover'])}")

    hits = sum(1 for b in books if b["cover"])
    print(f"cover hits: {hits}/86")
    json.dump({"generated": "2026-10-03", "count": len(books), "books": books},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"wrote {OUT_JSON}")

    # Joined markdown table
    def cell(s):
        st = s["status"]
        if st == "now":
            return "Available now"
        if st == "hold":
            return f"Hold {s['wait']}" if s.get("wait") else "Hold"
        return "—"
    lines = ["| # | Title | Author | Libby eBook | Libby Audio | Hoopla eBook | Hoopla Audio | BCCLS |",
             "|---|-------|--------|-----------|-------------|--------------|--------------|-------|"]
    for b in books:
        bc = b["bccls_formats"] if b["bccls_formats"] not in ("—", "") else "Not held"
        if b["bccls_copies"] and b["bccls_copies"] not in ("—", ""):
            bc += f" ({b['bccls_copies']})"
        # escape pipes
        vals = [str(b["num"]), b["title"], b["author"],
                cell(b["libby_ebook"]), cell(b["libby_audio"]),
                "Yes" if b["hoopla_ebook"]["status"] == "now" else "—",
                "Yes" if b["hoopla_audio"]["status"] == "now" else "—",
                bc]
        vals = [v.replace("|", "/") for v in vals]
        lines.append("| " + " | ".join(vals) + " |")
    open(OUT_MD, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"wrote {OUT_MD}")

if __name__ == "__main__":
    main()
