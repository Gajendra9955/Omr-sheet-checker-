"""Candidate page ka rang-roop (neela + jamuni). Sirf HTML/CSS ke tukde, Streamlit ke andar ke hisse nahi chhedte."""
import html

_G = "linear-gradient(135deg,#2563eb 0%,#7c3aed 100%)"

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600;800&display=swap');
.stApp,.stApp p,.stApp label,.stApp li,.stApp button,.stApp input,.stApp textarea,.stApp summary,.ak-hero,.ak-sh,.ak-q,.ak-note{font-family:"Noto Sans Devanagari","Source Sans Pro","Source Sans 3",sans-serif}
.ak-hero{background:%(g)s;color:#fff;border-radius:14px;padding:12px 14px;margin:0 0 8px;box-shadow:0 4px 12px rgba(79,70,229,.3)}
.ak-hero .t{font-size:1.25rem;font-weight:800;line-height:1.2}
.ak-hero .s{margin-top:3px;font-size:.88rem;opacity:.95}
.ak-hero .c{margin-top:4px;font-size:.72rem;opacity:.8}
.ak-steps{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 6px}
.ak-step{display:flex;gap:6px;align-items:center;padding:4px 10px;border-radius:999px;background:rgba(124,58,237,.09);border:1px solid rgba(124,58,237,.25);font-size:.8rem;line-height:1.2}
.ak-st-hd{font-size:.75rem;font-weight:700;opacity:.7;margin:2px 0 4px;letter-spacing:.03em}
.ak-steps{display:flex;flex-direction:column;gap:4px;margin:0 0 6px}
.ak-step{display:flex;gap:5px;align-items:center;padding:3px 8px;border-radius:8px;background:rgba(124,58,237,.05);border:1px solid rgba(124,58,237,.16);font-size:.74rem;line-height:1.25;opacity:.85}
.ak-qnum{font-weight:700;opacity:.75;font-size:.74rem}
.ak-n{flex:0 0 24px;height:24px;border-radius:50%%;background:%(g)s;color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center;font-size:.85rem}
.ak-warn{padding:6px 10px;border-radius:10px;background:rgba(217,119,6,.12);border:1px solid rgba(217,119,6,.4);font-weight:600;font-size:.8rem;margin:0 0 6px;line-height:1.3}
.ak-note{padding:10px 12px;border-radius:12px;background:rgba(37,99,235,.10);border:1px solid rgba(37,99,235,.35);font-weight:700;font-size:.9rem;margin:10px 0;line-height:1.4}
[data-testid="stFileUploaderDropzone"]{background:linear-gradient(135deg,rgba(37,99,235,.12),rgba(124,58,237,.18));border:2px dashed #7c3aed;border-radius:14px}
[data-testid="stFileUploaderDropzone"] button{background:linear-gradient(135deg,#2563eb,#7c3aed);border:0;font-weight:700}
[data-testid="stFileUploaderDropzone"] button,[data-testid="stFileUploaderDropzone"] button *{color:#fff !important}
.ak-sh{display:flex;align-items:center;gap:10px;margin:14px 0 6px;font-weight:800;font-size:1.2rem}
.ak-name{font-size:1.25rem;font-weight:800;margin:8px 0 6px;word-break:break-word}
.ak-chips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px}
.ak-chip{padding:3px 10px;border-radius:999px;font-size:.8rem;font-weight:600;background:rgba(37,99,235,.12);border:1px solid rgba(37,99,235,.3)}
.ak-chip.p{background:rgba(124,58,237,.12);border-color:rgba(124,58,237,.35)}
.ak-score{background:%(g)s;color:#fff;border-radius:18px;padding:18px;text-align:center;margin:6px 0 12px;box-shadow:0 6px 18px rgba(79,70,229,.35)}
.ak-score .l{font-size:.85rem;letter-spacing:.14em;opacity:.9}
.ak-score .v{font-size:2.6rem;font-weight:800;line-height:1.15}
.ak-score .v small{font-size:1.1rem;font-weight:600;opacity:.85}
.ak-tiles{display:flex;gap:8px;margin-bottom:10px}
.ak-tile{flex:1;text-align:center;border-radius:14px;padding:10px 4px;border:2px solid}
.ak-tile b{display:block;font-size:1.7rem;line-height:1.2}
.ak-tile span{font-size:.72rem;font-weight:700;letter-spacing:.03em}
.ak-tile.ok{border-color:#16a34a;background:rgba(22,163,74,.12)}.ak-tile.ok b{color:#16a34a}
.ak-tile.no{border-color:#ef4444;background:rgba(239,68,68,.12)}.ak-tile.no b{color:#ef4444}
.ak-tile.sk{border-color:#d97706;background:rgba(217,119,6,.12)}.ak-tile.sk b{color:#d97706}
.ak-acc{margin:4px 0 14px}
.ak-acc .r{display:flex;justify-content:space-between;font-size:.85rem;margin-bottom:4px;font-weight:600}
.ak-bar{height:10px;border-radius:999px;background:rgba(124,58,237,.18);overflow:hidden}
.ak-bar i{display:block;height:100%%;background:linear-gradient(90deg,#2563eb,#7c3aed);border-radius:999px}
.ak-q{border-left:5px solid #ef4444;border-radius:10px;padding:10px 12px;margin:8px 0;background:rgba(239,68,68,.07);line-height:1.4}
.ak-q.sk{border-left-color:#d97706;background:rgba(217,119,6,.08)}
.ak-q .qt{font-weight:700;margin-bottom:6px}
.ak-q .you,.ak-q .ans{color:inherit;font-weight:600;margin-top:4px}
.ak-q .bad{color:#dc2626;font-weight:700}
.ak-q .good{color:#16a34a;font-weight:700}
.ak-q .hi{display:block;font-size:.92em;font-weight:600;opacity:.95}
.ak-q .qh{margin:-2px 0 4px;font-weight:600}
.ak-verdict{text-align:center;font-weight:800;font-size:1rem;margin:0 0 10px;padding:8px 10px;border-radius:12px;background:rgba(124,58,237,.10);border:1px solid rgba(124,58,237,.3)}
.ak-wa{display:block;text-align:center;text-decoration:none!important;color:#fff!important;font-weight:800;padding:10px 12px;border-radius:999px;background:linear-gradient(135deg,#16a34a,#059669);margin:0 0 12px;box-shadow:0 4px 12px rgba(22,163,74,.35)}
.stButton button,.stDownloadButton button{background:%(g)s!important;color:#fff!important;border:0!important;font-weight:800!important;border-radius:12px!important}
.stButton button p,.stDownloadButton button p{color:#fff!important}
button[data-baseweb="tab"]{font-weight:800}
button[data-baseweb="tab"][aria-selected="true"]{color:#7c3aed}
[data-baseweb="tab-highlight"]{background:linear-gradient(90deg,#2563eb,#7c3aed)!important;height:3px}
.ak-ab{background:linear-gradient(135deg,#0f172a 0%%,#4f46e5 55%%,#7c3aed 100%%);color:#fff;border-radius:14px;padding:12px 14px;margin:2px 0 10px;box-shadow:0 4px 12px rgba(79,70,229,.3)}
.ak-ab .t{font-size:1.15rem;font-weight:800}.ak-ab .s{font-size:.82rem;opacity:.85;margin-top:2px}
.ak-ah{display:flex;align-items:center;gap:10px;margin:18px 0 8px;padding:9px 12px;border-radius:12px;color:#fff;font-weight:800;font-size:1.02rem;box-shadow:0 3px 10px rgba(0,0,0,.15)}
.ak-ah.c0{background:linear-gradient(135deg,#2563eb,#4f46e5)}.ak-ah.c1{background:linear-gradient(135deg,#7c3aed,#c026d3)}
.ak-ah.c2{background:linear-gradient(135deg,#059669,#0d9488)}.ak-ah.c3{background:linear-gradient(135deg,#ea580c,#d97706)}
.ak-ah.c4{background:linear-gradient(135deg,#dc2626,#e11d48)}
.ak-at{display:grid;grid-template-columns:repeat(auto-fit,minmax(92px,1fr));gap:8px;margin:6px 0 10px}
.ak-ac{color:#fff;border-radius:12px;padding:10px 6px;text-align:center}
.ak-ac b{display:block;font-size:1.5rem;line-height:1.15}.ak-ac span{font-size:.7rem;font-weight:700;letter-spacing:.03em;opacity:.95}
.ak-ac.b{background:linear-gradient(135deg,#2563eb,#3b82f6)}.ak-ac.p{background:linear-gradient(135deg,#7c3aed,#a855f7)}
.ak-ac.g{background:linear-gradient(135deg,#16a34a,#22c55e)}.ak-ac.r{background:linear-gradient(135deg,#dc2626,#ef4444)}
.ak-ac.a{background:linear-gradient(135deg,#d97706,#f59e0b)}.ak-ac.t{background:linear-gradient(135deg,#0d9488,#14b8a6)}
.ak-q .m{opacity:.7;font-weight:600}
</style>""" % {"g": _G}


def _e(x):
    return html.escape(str(x), quote=True)


def hero(title, subtitle, credit):
    return ('<div class="ak-hero"><div class="t">%s</div><div class="s">%s</div><div class="c">%s</div></div>'
            % (_e(title), _e(subtitle), _e(credit)))


def notice(text):
    return '<div class="ak-note">%s</div>' % _e(text)


def step_head(n, text):
    return '<div class="ak-sh"><div class="ak-n">%s</div><div>%s</div></div>' % (_e(n), _e(text))


def result_head(name, cand_id, cat, shift, manual=False):
    chips = []
    if cand_id:
        chips.append('<span class="ak-chip">ID: %s</span>' % _e(cand_id))
    if cat:
        chips.append('<span class="ak-chip p">%s</span>' % _e(cat))
    chips.append('<span class="ak-chip">%s%s</span>' % (_e(shift), " (aapne khud chuni)" if manual else ""))
    return '<div class="ak-name">%s</div><div class="ak-chips">%s</div>' % (_e(name), "".join(chips))


def score_card(score, total):
    return ('<div class="ak-score" data-k="Score" data-v="%s / %s"><div class="l">SCORE</div><div class="v">%s <small>/ %s</small></div></div>'
            % (_e(score), _e(total), _e(score), _e(total)))


def tiles(correct, wrong, unattempted):
    def t(cls, label, v):
        return '<div class="ak-tile %s" data-k="%s" data-v="%s"><b>%s</b><span>%s</span></div>' % (cls, label, _e(v), _e(v), label.upper())
    return '<div class="ak-tiles">%s%s%s</div>' % (t("ok", "Correct", correct), t("no", "Wrong", wrong), t("sk", "Unattempted", unattempted))


def accuracy(correct, wrong, total_q=110):
    att = correct + wrong
    pct = round(100.0 * correct / att, 1) if att else 0.0
    return ('<div class="ak-acc"><div class="r"><span>Accuracy: %s%%</span><span>Attempted: %d / %d</span></div>'
            '<div class="ak-bar"><i style="width:%s%%"></i></div></div>' % (pct, att, total_q, min(100.0, pct)))


def admin_banner():
    return '<div class="ak-ab"><div class="t">🛠️ Admin Panel</div><div class="s">Keys, papers, reports aur results yahin se sambhalein</div></div>'


def admin_head(icon, title):
    """Rangeen section ka heading (har baar agla rang)."""
    c = sum(map(ord, title)) % 5
    return '<div class="ak-ah c%d"><span>%s</span><span>%s</span></div>' % (c, _e(icon), _e(title))


def admin_tiles(items):
    """items: [(label, value, rang)] rang: b p g r a t"""
    return '<div class="ak-at">%s</div>' % "".join(
        '<div class="ak-ac %s"><b>%s</b><span>%s</span></div>' % (c, _e(v), _e(l).upper()) for l, v, c in items)


def verdict(score, total):
    try:
        pct = 100.0 * float(score) / float(total)
    except Exception:
        return ""
    if pct >= 60:
        msg = "🌟 Shandar score! Bahut badhiya."
    elif pct >= 50:
        msg = "👍 Achha prayas. Thoda aur, aap kar sakte hain."
    elif pct >= 30:
        msg = "💪 Mehnat jaari rakhein, agli baar behtar hoga."
    else:
        msg = "📚 Himmat na haarein, galtiyon se seekhein."
    return '<div class="ak-verdict">%s</div>' % msg


def share_button(score, total, url):
    from urllib.parse import quote
    txt = "Maine OMR Score Calculator par apna score nikala: %s / %s. Aap bhi apna score check karein: %s" % (score, total, url)
    return '<a class="ak-wa" href="https://wa.me/?text=%s" target="_blank" rel="noopener">📲 WhatsApp par score share karein</a>' % quote(txt)


def _hi(t):
    return '<span class="hi">%s</span>' % _e(t) if t else ""


def qcard(q, text, your, your_txt, right, right_txt, kind="wrong", text_hi="", your_hi="", right_hi=""):
    """Label kaala (theme ka rang), bracket ke baad ka jawab galat=laal, sahi=hara."""
    if your == "-":
        mine = '<span class="m">chhoda</span>'
    else:
        mine = '<b>(%s)</b> <span class="bad">%s%s</span>' % (_e(your), _e(your_txt), _hi(your_hi))
    cls = "ak-q sk" if kind == "skip" else "ak-q"
    qh = '<div class="qh">%s</div>' % _e(text_hi) if text_hi else ""
    return (
        '<div class="%s"><div class="qt">Q.%s %s</div>%s<div class="you">Aapka jawab: %s</div>'
        '<div class="ans">Sahi jawab: <b>(%s)</b> <span class="good">%s%s</span></div></div>'
        % (cls, _e(q), _e(text), qh, mine, _e(right), _e(right_txt), _hi(right_hi))
    )
