"""Validate data/review/juz-XX.json (pre-attempt study sheet). See REVIEW_GUIDE.md.

    python3 tools/validate_review.py 2        # one or more ajza
    python3 tools/validate_review.py          # every juz that has a review file

Checks: schema, 80-130 items, kinds, refs inside the juz, every part of `w` appears in the
cited ayah text, no duplicate words, fawaed cover every page of the juz in order.
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from juz_meta import ayat, pages, SURAH_NAMES  # noqa: E402
SRC = os.path.join(ROOT, "source")
NAME2NUM = {n: i + 1 for i, n in enumerate(SURAH_NAMES)}
KINDS = {"lex", "ref", "re"}


def norm(s):
    s = re.sub(r"[ً-ْٰـ_ۖ-ۭ]", "", s or "").replace("/", " ")
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ٱ", "ا").replace("ى", "ي").replace("ة", "ه")
    return re.sub(r"\s+", " ", s).strip()


def check(j):
    p = os.path.join(ROOT, "data", "review", f"juz-{j:02d}.json")
    if not os.path.exists(p):
        return [f"missing {p}"]
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        return [f"invalid JSON: {e}"]
    errs = []
    if d.get("juz") != j:
        errs.append("juz field mismatch")
    for k in ("intro", "repeats", "sections", "fawaed"):
        if not d.get(k):
            errs.append(f"missing/empty '{k}'")
    valid = set(ayat(j))
    n, seen = 0, set()
    for s in d.get("sections", []):
        if not s.get("title") or not s.get("range") or not s.get("items"):
            errs.append(f"section missing title/range/items: {s.get('title')}")
        for it in s.get("items", []):
            n += 1
            r, w = it.get("r", ""), it.get("w", "")
            tag = f"[{r}] {w[:30]}"
            if not w or not it.get("m"):
                errs.append(f"{tag}: needs w and m")
            if it.get("k") not in KINDS:
                errs.append(f"{tag}: k must be lex/ref/re")
            for tk in ("t", "ta"):
                if tk in it and not it[tk]:
                    errs.append(f"{tag}: empty {tk} (omit the key instead)")
            m = re.match(r"^(.+?):\s*(\d+)(?:\s*[-–]\s*(\d+))?$", r)
            if not m or m.group(1).strip() not in NAME2NUM:
                errs.append(f"{tag}: bad ref (use 'السورة: N' or 'السورة: N–M')")
                continue
            sn = NAME2NUM[m.group(1).strip()]
            a1 = int(m.group(2)); a2 = int(m.group(3) or a1)
            txt = []
            for a in range(a1, a2 + 1):
                if (sn, a) not in valid:
                    errs.append(f"{tag}: {sn}:{a} not in juz {j}")
                    continue
                txt.append(json.load(open(os.path.join(SRC, "ayat", f"{sn:03d}_{a:03d}.json"), encoding="utf-8"))["ayah"])
            full = norm(" ".join(txt))
            if it.get("k") != "re" or len(w) < 40:
                for part in re.split(r"\s*(?:…|\.\.\.)\s*", w):
                    if norm(part) and norm(part) not in full and txt:
                        errs.append(f"{tag}: '{part}' not found verbatim in ayah text of {r}")
            key = norm(w)
            if key in seen:
                errs.append(f"{tag}: duplicate word entry")
            seen.add(key)
    if not 80 <= n <= 130:
        errs.append(f"{n} items (expected 80-130)")
    p1, p2 = pages(j)
    got = [f.get("p") for f in d.get("fawaed", [])]
    want = [str(x) for x in range(p1, p2 + 1)
            if json.load(open(os.path.join(SRC, "fawaed", f"{x:03d}.json"), encoding="utf-8")).get("items")]
    if got != want:
        errs.append(f"fawaed pages {got} != expected {want}")
    for f in d.get("fawaed", []):
        if not f.get("items"):
            errs.append(f"fawaed page {f.get('p')} empty")
    for r in d.get("repeats", []):
        if not r.get("w") or not r.get("notes"):
            errs.append("repeat entry needs w and notes")
    return errs


if __name__ == "__main__":
    js = [int(x) for x in sys.argv[1:]] or [j for j in range(1, 31) if os.path.exists(os.path.join(ROOT, "data", "review", f"juz-{j:02d}.json"))]
    bad = 0
    for j in js:
        e = check(j)
        print(f"juz {j}: " + ("OK" if not e else f"{len(e)} problem(s)"))
        for x in e:
            print("   -", x)
        bad += bool(e)
    sys.exit(1 if bad else 0)
