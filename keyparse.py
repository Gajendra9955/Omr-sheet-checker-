"""Answer key PDF (keyTemplate) se shift ka naam aur 110 jawab nikalta hai. Streamlit ki zaroorat nahi."""
import io
import re

MAX_PDF = 5 * 1024 * 1024
ROW = re.compile(r"^\s*(\d{1,3})\s+(\d{6,})\s+(.+?)\s*$")


def parse_key_pdf(data):
    """-> {'shift': str, 'key': str (110 akshar ya ''), 'problems': [str]}"""
    out = {"shift": "", "key": "", "problems": []}
    if len(data) > MAX_PDF:
        out["problems"].append("PDF bahut badi hai (5 MB se chhoti chahiye).")
        return out
    try:
        import pypdf
        rd = pypdf.PdfReader(io.BytesIO(data))
        if rd.is_encrypted or len(rd.pages) > 20:
            out["problems"].append("PDF locked hai ya bahut lambi hai.")
            return out
        text = "\n".join((p.extract_text() or "") for p in rd.pages)
    except Exception:
        out["problems"].append("PDF padhi nahi ja saki.")
        return out
    m = re.search(r"Subject Name\s+(.+)", text)
    if m:
        out["shift"] = " ".join(m.group(1).split())
    ans = {}
    for line in text.split("\n"):
        r = ROW.match(line)
        if not r:
            continue
        q, rest = int(r.group(1)), r.group(3).upper()
        tok = rest.split()
        letter = tok[0] if tok else ""
        if "CORRECT" not in rest or letter not in ("A", "B", "C", "D"):
            out["problems"].append("Sawaal %d ki row alag tarah ki hai: %s" % (q, rest[:40]))
            continue
        if q in ans and ans[q] != letter:
            out["problems"].append("Sawaal %d do baar alag jawab ke saath hai." % q)
        ans[q] = letter
    if not ans:
        out["problems"].append("PDF mein koi answer row nahi mili. Ye key template PDF nahi lagti.")
        return out
    missing = [q for q in range(1, 111) if q not in ans]
    extra = [q for q in ans if q < 1 or q > 110]
    if missing:
        out["problems"].append("Ye sawaal nahi mile: " + ", ".join(map(str, missing[:15])))
    if extra:
        out["problems"].append("Faltu sawaal numbers: " + ", ".join(map(str, extra[:10])))
    if not missing and not extra and not out["problems"]:
        out["key"] = "".join(ans[q] for q in range(1, 111))
    return out


# ---------------------------------------------------------------- question paper PDF
_DEVA = re.compile(r"[ऀ-ॿ]")
_Q_HEAD = re.compile(r"(?m)^\s*Q\.(\d{1,3})\b")
MAX_PAPER = 8 * 1024 * 1024


def _pdf_text(data, max_pages):
    import pypdf
    rd = pypdf.PdfReader(io.BytesIO(data))
    if rd.is_encrypted or len(rd.pages) > max_pages:
        raise ValueError("locked ya bahut lambi")
    return "\n".join((p.extract_text() or "") for p in rd.pages)


def classify_pdf(data):
    """'key', 'paper' ya 'unknown'."""
    if len(data) > MAX_PAPER:
        return "unknown"
    try:
        text = _pdf_text(data, 40)
    except Exception:
        return "unknown"
    if len(_Q_HEAD.findall(text)) >= 20:
        return "paper"
    if len([1 for ln in text.split("\n") if ROW.match(ln) and "CORRECT" in ln.upper()]) >= 20:
        return "key"
    return "unknown"


def _english(s):
    """Pehle Devanagari akshar se pehle ka hissa (English). Safai ke saath."""
    m = _DEVA.search(s)
    if m:
        s = s[:m.start()]
    s = s.replace("\xa0", " ")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"[\s/'\"]+$", "", s).strip()
    return s


_C = "[\u0915-\u0939\u0958-\u095f]"
_I_FIX = re.compile("\u093f(" + "(?:" + _C + "\u094d)*" + _C + ")")
_REPH_FIX = re.compile("(" + "(?:" + _C + "\u094d)*" + _C + ")([\u093e-\u094c\u0901\u0902\u093c]*)\u0930\u094d")


def _hindi(s):
    """Devanagari wala hissa. PDF ke font ki aam galtiyan (ि aur reph ki jagah) thik karta hai. Poori sahi nahi hoti."""
    m = _DEVA.search(s)
    if not m:
        return ""
    s = s[m.start():].replace("\xa0", " ")
    s = _I_FIX.sub(lambda x: x.group(1) + "\u093f", s)
    s = _REPH_FIX.sub(lambda x: "\u0930\u094d" + x.group(1) + x.group(2), s)
    s = s.replace("\u0943 ", "\u0943")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"^[/'\"\s]+|[/\s]+$", "", s)
    return s


def parse_paper_pdf(data):
    """-> {'title': str, 'questions': {n: {'q','A','B','C','D'}}, 'problems': [str]}  (sirf English hissa)"""
    out = {"title": "", "questions": {}, "problems": []}
    if len(data) > MAX_PAPER:
        out["problems"].append("PDF bahut badi hai (8 MB se chhoti chahiye).")
        return out
    try:
        text = _pdf_text(data, 40)
    except Exception:
        out["problems"].append("PDF padhi nahi ja saki.")
        return out
    first = next((ln.strip() for ln in text.split("\n") if ln.strip()), "")
    out["title"] = " ".join(first.replace("\xa0", " ").split()) if not first.startswith("Q.") else ""
    parts = _Q_HEAD.split(text)
    for i in range(1, len(parts), 2):
        n = int(parts[i])
        body = parts[i + 1]
        pieces = re.split(r"(?m)^\s*\(([A-D])\)", body)
        qtxt = re.sub(r"\d+(\.\d+)?\s*Mark\s*$", "", pieces[0].replace("\xa0", " ").strip())
        qtxt = re.sub(r"\s*\d+(\.\d+)?\s*Marks?\b", "", qtxt)
        letters = pieces[1::2]
        if letters != list("ABCD"):
            out["problems"].append("Q.%d: options A-D poore nahi mile." % n)
            continue
        rec = {"q": _english(qtxt), "qh": _hindi(qtxt)}
        for letter, txt in zip(letters, pieces[2::2]):
            rec[letter] = _english(txt)
            rec[letter + "h"] = _hindi(txt)
        if not rec["q"] or any(not rec[x] for x in "ABCD"):
            out["problems"].append("Q.%d: sawaal ya koi option khali (Hindi-only ya image ho sakta hai)." % n)
        if n in out["questions"]:
            out["problems"].append("Q.%d do baar hai." % n)
        out["questions"][n] = rec
    missing = [q for q in range(1, 111) if q not in out["questions"]]
    extra = [q for q in out["questions"] if q < 1 or q > 110]
    if missing:
        out["problems"].append("Ye sawaal nahi mile: " + ", ".join(map(str, missing[:15])))
    if extra:
        out["problems"].append("Faltu sawaal numbers: " + ", ".join(map(str, extra[:10])))
    return out


def _alnum(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def guess_shift(filename, candidates):
    """File ke naam se milta-julta shift naam (sabse lamba match). Nahi mila to ''."""
    fn = _alnum(filename)
    best = ""
    for c in candidates:
        cn = _alnum(c)
        if cn and cn in fn and len(cn) > len(_alnum(best)):
            best = c
    return best


def title_matches(title, shift):
    """Paper ka title ('STATION MASTER 13 Oct 2026 S1') chuni hui shift ke naam ka hissa ho."""
    t = _alnum(title)
    return bool(t) and _alnum(shift).startswith(t)
