import os
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

# Station Master tablet-test sheet ka fixed layout (image width 482 px par)
XL = [69, 111, 153, 195, 330, 372, 414, 456]


os.environ.setdefault("OMP_THREAD_LIMIT", "1")

# Screenshot chhoti/badi, pink/lal koi bhi ho: header ko kai alag (threshold, zoom) settings se padha jata hai.
# Title: kam threshold; ID aur naam: Otsu (apne aap).
TITLE_VARIANTS = [(t, k) for t in (110, 130, 150) for k in (3, 4, 6)]
AUTO_VARIANTS = [("otsu", 3), ("otsu", 4), ("otsu", 6)]
ID_CFG = "--psm 7 -c tessedit_char_whitelist=0123456789"
# Doosra layout: title ek hi line mein (upar-neeche beech mein) aur naam daayein, neeche, title se chipka hua.
ONE_VARIANTS = [(110, 3), (130, 4), (150, 4), (130, 6)]
ONE_BOX = (30, 14, 330, 46)
NAME_BOX_RIGHT = (245, 34, 425, 52)


def _prep(img, s, box, thr, k):
    """Screenshot ke ek hisse (box, 482 px width ke hisaab se) ko OCR ke liye saaf karta hai."""
    x0, y0, x1, y1 = box
    c = img[int(y0 * s):int(y1 * s), int(x0 * s):int(x1 * s)]
    if c.size == 0:
        return None
    m = c.min(axis=2)
    f = k / s
    m = cv2.resize(m, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC if f > 1 else cv2.INTER_AREA)
    if thr == "otsu":
        _, b = cv2.threshold(m, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    else:
        _, b = cv2.threshold(m, thr, 255, cv2.THRESH_BINARY)
    return cv2.copyMakeBorder(cv2.bitwise_not(b), 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)


def _ocr_job(job):
    import pytesseract

    img, s, box, cfg, thr, k = job
    try:
        b = _prep(img, s, box, thr, k)
        if b is None:
            return ""
        return " ".join(pytesseract.image_to_string(b, config=cfg).split())
    except Exception:
        return ""


def _clean_name(t):
    t = re.sub(r"[^A-Za-z .'-]", " ", t)
    toks = [w.strip("'-.") for w in t.split()]
    toks = [w for w in toks if w]
    while len(toks) > 2 and len(toks[-1]) <= 2:
        toks.pop()
    return " ".join(toks).title()


def _most_common(items):
    items = [x for x in items if x]
    if not items:
        return ""
    return Counter(items).most_common(1)[0][0]


def read_header(data):
    """Upar ki patti se naam, candidate ID aur shift ka text. Fail hone par sab khali.

    l1 / l2: title ki pehli aur doosri line, alag-alag settings se padhe hue kai text.
    """
    out = {"name": "", "cand_id": "", "shift_text": "", "shift_alt": "", "l1": [], "l2": []}
    try:
        arr = np.frombuffer(data, np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if img is None:
            return out
        s = img.shape[1] / 482.0
        jobs = []
        for thr, k in TITLE_VARIANTS:
            jobs.append((img, s, (30, 0, 335, 31), "--psm 7", thr, k))
        for thr, k in TITLE_VARIANTS:
            jobs.append((img, s, (30, 31, 150, 62), "--psm 7", thr, k))
        for thr, k in AUTO_VARIANTS:
            jobs.append((img, s, (335, 0, 425, 31), ID_CFG, thr, k))
        for thr, k in AUTO_VARIANTS:
            jobs.append((img, s, (75, 31, 425, 62), "--psm 7", thr, k))
        for thr, k in ONE_VARIANTS:
            jobs.append((img, s, ONE_BOX, "--psm 7", thr, k))
        for thr, k in AUTO_VARIANTS:
            jobs.append((img, s, NAME_BOX_RIGHT, "--psm 7", thr, k))
        with ThreadPoolExecutor(max_workers=4) as ex:
            res = list(ex.map(_ocr_job, jobs))
    except Exception:
        return out
    n = len(TITLE_VARIANTS)
    m = len(AUTO_VARIANTS)
    l1 = res[:n]
    l2 = res[n:2 * n]
    ids = [re.sub(r"\D", "", t) for t in res[2 * n:2 * n + m]]
    names = [_clean_name(t) for t in res[2 * n + m:2 * n + 2 * m]]
    one = res[2 * n + 2 * m:2 * n + 2 * m + len(ONE_VARIANTS)]
    names_r = [_clean_name(t) for t in res[2 * n + 2 * m + len(ONE_VARIANTS):]]
    single = sum(1 for t in one if re.search(r"20\d\d", t)) >= 2
    out["l1"] = l1 + [t for t in one if t]
    out["l2"] = l2
    out["shift_text"] = (_most_common(l1) + " " + _most_common(l2)).strip()
    out["shift_alt"] = out["shift_text"]
    good_ids = [x for x in ids if 8 <= len(x) <= 10]
    out["cand_id"] = _most_common(good_ids)
    good_names = [x for x in names if len(x) >= 3]
    best = Counter(good_names).most_common(1)
    if single:
        good_r = [x for x in names_r if len(x) >= 3]
        top_r = Counter(good_r).most_common(1)
        if top_r and top_r[0][1] >= 2:
            good_names = good_r
    out["name"] = _most_common(good_names)
    return out


# ---------------------------------------------------------------- doosra tareeka (jab fixed hisse fail hon)
GEN_VARIANTS = [(130, 11), ("otsu", 11), ("otsu", 6), (130, 6)]
_TITLE_WORDS = {"station", "master", "goods", "train", "manager", "oct", "october", "nov", "november", "sep",
                "september", "dec", "december", "jan", "feb", "mar", "apr", "may", "jun", "jul", "aug",
                "cancel", "submit", "answers", "signature", "attempted", "not", "marked", "review", "for"}


def _gen_words(job):
    """Poore header ko ek saath padhkar [(text, x, y)] deta hai (482 px width ke hisaab se)."""
    import pytesseract

    img, thr, psm = job
    try:
        s = img.shape[1] / 482.0
        c = img[0:int(66 * s), :]
        z = 4
        m = c.min(axis=2)
        m = cv2.resize(m, None, fx=z / s, fy=z / s, interpolation=cv2.INTER_CUBIC)
        if thr == "otsu":
            _, b = cv2.threshold(m, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        else:
            _, b = cv2.threshold(m, thr, 255, cv2.THRESH_BINARY)
        b = cv2.copyMakeBorder(cv2.bitwise_not(b), 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
        d = pytesseract.image_to_data(b, config="--psm %d" % psm, output_type=pytesseract.Output.DICT)
        out = []
        for i, t in enumerate(d["text"]):
            t = t.strip()
            if t and float(d["conf"][i]) >= 0:
                out.append((t, (d["left"][i] - 20) / z, (d["top"][i] - 20) / z))
        return out
    except Exception:
        return []


def _gen_parse(words):
    """Ek padhe hue words ki list se: ID, title ke kai ummeedwar text, naam."""
    ids = [re.sub(r"\D", "", t) for t, x, y in words if len(re.sub(r"\D", "", t)) in (8, 9, 10) and sum(ch.isdigit() for ch in t) >= len(t) - 1]
    if not words:
        return "", [], ""
    ws = sorted(words, key=lambda w: (round(w[2] / 9), w[1]))
    year = next(((n, w) for n, w in enumerate(ws) if re.match(r"^20\d{1,2}\W?$", w[0])), None)
    titles = []
    name_ws = []
    if year is not None:
        n, yw = year
        line = [w for w in ws if abs(w[2] - yw[2]) <= 8 and w[1] <= yw[1]]
        line = [w for w in line if not re.fullmatch(r"\d{8,10}", w[0])]
        base = " ".join(w[0] for w in sorted(line, key=lambda w: w[1]))
        nxt_same = [w for w in ws if abs(w[2] - yw[2]) <= 8 and w[1] > yw[1] and len(w[0]) <= 3 and w[1] < yw[1] + 60]
        nxt_low = [w for w in ws if 12 < w[2] - yw[2] < 40 and w[1] < 260 and len(w[0]) <= 3]
        a = " ".join(w[0] for w in sorted(nxt_same, key=lambda w: w[1])[:1])
        b = " ".join(w[0] for w in sorted(nxt_low, key=lambda w: w[1]))
        for extra in ("", a, b, (a + " " + b).strip()):
            titles.append((base + " " + extra).strip())
        name_ws = [w for w in ws if w[2] >= yw[2] - 8 and w[1] > yw[1] + 20 and not (abs(w[2] - yw[2]) <= 8 and w[1] <= yw[1] + 60 and len(w[0]) <= 3)]
    else:
        name_ws = [w for w in ws if w[2] > 30]
    cand = []
    for t, x, y in name_ws:
        w = re.sub(r"[^A-Za-z'-]", "", t).strip("'-")
        if len(w) >= 3 and w.lower() not in _TITLE_WORDS and not re.search(r"\d", t):
            cand.append(w)
    return (Counter(ids).most_common(1)[0][0] if ids else ""), titles, " ".join(cand).title() if len(cand) >= 2 else ""


def read_header_generic(data):
    """Jab fixed hisse kaam na karein: poora header padhkar ID, shift ke texts aur naam dhundhta hai.
    Returns {cand_id, name, titles[]}. Fail hone par sab khali."""
    out = {"cand_id": "", "name": "", "titles": []}
    try:
        img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            return out
        with ThreadPoolExecutor(max_workers=4) as ex:
            runs = list(ex.map(_gen_words, [(img, t, p) for t, p in GEN_VARIANTS]))
    except Exception:
        return out
    ids, names, titles = [], [], []
    for n, words in enumerate(runs):
        i, t, nm = _gen_parse(words)
        if i:
            ids.append(i)
        if nm and GEN_VARIANTS[n][0] == "otsu":      # naam ke liye Otsu wali padhaai zyada bharosemand
            names.append(nm)
        titles += [x for x in t if x]
    out["cand_id"] = _most_common(ids)
    top = Counter(names).most_common(1)
    out["name"] = top[0][0] if top and top[0][1] >= 2 else ""      # do baar ek hi naam na mile to typed naam chalega
    out["titles"] = titles
    return out


_MONTHS = "jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec"


def _canon(t):
    """'5 October 2026' aur '05 Oct 2026' ko ek jaisa bana deta hai."""
    return re.sub(r"\b0*(\d{1,2})\s*(" + _MONTHS + r")[a-z]*\.?\s*(\d{4})", r"\1 \2 \3", str(t), flags=re.I)


def _norm(t):
    t = _canon(t)
    t = re.sub(r"[^A-Z0-9]", "", t.upper().replace("$", "S"))
    return t.replace("0", "O").replace("I", "1").replace("L", "1")


def match_shift(texts, names, aliases=None):
    """Screenshot ke shift text (ek ya kai) ko keys ke naam ya unke alias se exact milata hai.

    texts: ek string ya strings ki list. aliases: {alias naam: shift ka naam}.
    Na mile to None.
    """
    if isinstance(texts, str):
        texts = [texts]
    norm_names = {_norm(nm): nm for nm in names}
    norm_alias = {}
    for a, nm in (aliases or {}).items():
        if _norm(a):
            norm_alias[_norm(a)] = nm
    for tx in texts:
        if not tx:
            continue
        t = _norm(tx)
        if t in norm_names:
            return norm_names[t]
        if t in norm_alias:
            return norm_alias[t]
    return None


def pick_shift(hd, names, aliases=None):
    """read_header ke kai padhe hue texts se vote karke shift chunta hai. Pakka na ho to None.

    Sirf tabhi chunta hai jab ek shift ko kam se kam 2 baar (ya sirf ek hi koshish ho to 1 baar)
    vote mile aur wo doosre se kam se kam double ho. Isse ek galat padha text galat shift nahi chunwata.
    """
    l1 = [t for t in hd.get("l1", []) if t]
    l2 = [t for t in hd.get("l2", []) if t] + [""]
    if not l1 and hd.get("shift_text"):
        l1 = [hd["shift_text"]]

    def tally(second_lines):
        v = Counter()
        for a in l1:
            for b in second_lines:
                m = match_shift([(a + " " + b).strip()], names, aliases)
                if m:
                    v[m] += 1
        return v

    votes = tally(l2)
    if not votes:
        # Aakhri akshar aksar galat padha jata hai: B->8, D->0, A->4. Sirf tab try karte hain jab kuch na mile.
        fix = {"8": "B", "0": "D", "4": "A"}
        fixed = []
        for b in l2:
            b2 = b.strip()
            if b2 and b2[-1] in fix:
                fixed.append(b2[:-1] + fix[b2[-1]])
        votes = tally(fixed)
    if not votes:
        return None
    ranked = votes.most_common()
    top, n1 = ranked[0]
    n2 = ranked[1][1] if len(ranked) > 1 else 0
    need = min(2, max(1, len(l1) * len(l2)))
    if n1 >= need and n1 >= 2 * n2:
        return top
    return None


def scan(data):
    """Image bytes -> ({question: 'A'/'B'/'C'/'D'}, filled bubble count)."""
    arr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        return None, 0
    m = img.max(axis=2)
    s = m.shape[1] / 482.0
    n, _, stats, cen = cv2.connectedComponentsWithStats((m < 90).astype(np.uint8))
    blobs = []
    for i in range(1, n):
        w = stats[i, 2] / s
        h = stats[i, 3] / s
        cx = cen[i][0] / s
        cy = cen[i][1] / s
        if 18 < w < 36 and 18 < h < 36 and 115 < cy < 2440:
            blobs.append((cx, cy))
    res = {}
    for cx, cy in blobs:
        side = int(cx > 240)
        q = side * 55 + int(round((cy - 142) / 42.17)) + 1
        opt = "ABCD"[int(np.argmin([abs(cx - x) for x in XL[4 * side:4 * side + 4]]))]
        if 1 <= q <= 110:
            res[q] = opt
    return res, len(blobs)


# ---------------------------------------------------------------- valid OMR jaanch
MAX_FILE = 10 * 1024 * 1024        # upload ki limit
MAX_ZIP_IMG = 12 * 1024 * 1024     # ZIP ke andar ki ek image ki limit
MAX_ZIP_TOTAL = 25 * 1024 * 1024   # ZIP ke andar ki sab images milakar
MAX_ZIP_ENTRIES = 20
RATIO_MIN, RATIO_MAX = 0.172, 0.202   # OMR screenshot ki chaudai/lambai (asli: 0.187)
_GX = np.array([69, 111, 153, 195, 330, 372, 414, 456], float)
_GY = 142 + 42.17 * np.arange(55)
_GP = np.array([(x, y) for y in _GY for x in _GX])      # 440 bubbles (110 sawaal x 4)
_GA = np.linspace(0, 2 * np.pi, 32, endpoint=False)
_GR = np.arange(0, 23, 1.0)
_GDX = _GR[:, None] * np.cos(_GA)[None, :]
_GDY = _GR[:, None] * np.sin(_GA)[None, :]


def is_zip(data):
    return data[:2] == b"PK"


def images_from_zip(data):
    """ZIP ke andar ki images (bytes ki list). Disk par kuch nahi likhta. Galat ya bhari ZIP par [] deta hai."""
    import io
    import zipfile

    out = []
    try:
        if len(data) > MAX_FILE:
            return out
        z = zipfile.ZipFile(io.BytesIO(data))
        total = 0
        for zi in z.infolist()[:MAX_ZIP_ENTRIES]:
            if zi.is_dir() or (zi.flag_bits & 0x1):
                continue
            if not zi.filename.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            if zi.file_size > MAX_ZIP_IMG:
                continue
            total += zi.file_size
            if total > MAX_ZIP_TOTAL:
                break
            with z.open(zi) as f:
                b = f.read(MAX_ZIP_IMG + 1)
            if len(b) <= MAX_ZIP_IMG:
                out.append(b)
    except Exception:
        return []
    return out


def validate_omr(data):
    """Kya ye Station Master / GTM jaisi OMR sheet ka screenshot hai? Returns (ok, kaaran)."""
    try:
        import io
        from PIL import Image

        im = Image.open(io.BytesIO(data))
        w, h = im.size
        fmt = im.format
    except Exception:
        return False, "image nahi hai"
    if fmt not in ("JPEG", "PNG", "MPO"):
        return False, "format"
    if w < 280 or w > 4000 or h > 20000 or w * h > 30_000_000:
        return False, "size"
    if not (RATIO_MIN <= w / h <= RATIO_MAX):
        return False, "shape"
    try:
        img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            return False, "decode"
        hh, ww = img.shape[:2]
        s = ww / 482.0
        g = img[:, :, 1].astype(np.float32)
        xs = np.clip(np.rint((_GP[:, 0, None, None] + _GDX[None]) * s).astype(int), 0, ww - 1)
        ys = np.clip(np.rint((_GP[:, 1, None, None] + _GDY[None]) * s).astype(int), 0, hh - 1)
        prof = g[ys, xs].mean(axis=2)
        inner = prof[:, 8:14].mean(axis=1)
        ring = prof[:, 15:19].min(axis=1)
        empty = (inner > 150) & (ring < inner - 25)
        filled = (prof[:, 6:14].mean(axis=1) < 90) & ~empty
        n_empty = int(empty.sum())
        n_all = n_empty + int(filled.sum())
    except Exception:
        return False, "decode"
    total = len(_GP)
    if n_all >= 0.85 * total and n_empty >= 0.6 * total:
        return True, ""
    return False, "pattern"


def evaluate(res, key, pos=1.0, neg=1.0 / 3):
    """res = scan() ka output, key = 110 letters ('*' = dropped question, sabko marks)."""
    rows = []
    ok = wr = na = 0
    for q in range(1, 111):
        k = key[q - 1]
        a = res.get(q, "-")
        if k == "*":
            ok += 1
            status = "Dropped (full marks)"
        elif a == "-":
            na += 1
            status = "Unattempted"
        elif a == k:
            ok += 1
            status = "Correct"
        else:
            wr += 1
            status = "Wrong"
        rows.append({"Q": q, "Your Answer": a, "Correct Answer": k, "Status": status})
    score = round(ok * pos - wr * neg, 2)
    return {
        "correct": ok,
        "wrong": wr,
        "unattempted": na,
        "score": score,
        "total": round(110 * pos, 2),
        "rows": rows,
    }
