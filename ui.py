"""Candidate page ka rang-roop (neela + jamuni). Sirf HTML/CSS ke tukde, Streamlit ke andar ke hisse nahi chhedte."""
import html

_G = "linear-gradient(135deg,#2563eb 0%,#7c3aed 100%)"

CSS = """<style>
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
.ak-q .you{color:#ef4444;font-weight:600}
.ak-q .ans{color:#16a34a;font-weight:600}
.ak-q .m{opacity:.7;font-weight:600}
</style>""" % {"g": _G}


def _e(x):
    return html.escape(str(x), quote=True)


def hero(title, subtitle, credit):
    return ('<div class="ak-hero"><div class="t">%s</div><div class="s">%s</div><div class="c">%s</div></div>'
            % (_e(title), _e(subtitle), _e(credit)))


def quick_steps():
    steps = ["TCS की साइट से आपकी OMR शीट(ZIP) डाउनलोड करें", "वो OMR शीट (ZIP या JPEG) इस साइट में अपलोड करें", "स्कोर देखें और डाउनलोड करें"]
    head = '<div class="ak-st-hd">Steps</div>'
    rows = "".join(
        '<div class="ak-step"><span class="ak-qnum">%d.</span><span>%s</span></div>'
        % (i + 1, _e(t))
        for i, t in enumerate(steps)
    )
    warn = '<div class="ak-warn">⚠️ स्क्रीनशॉट अपलोड नहीं होगा, केवल मूल ZIP या JPEG फोटो।</div>'
    return head + '<div class="ak-steps">' + rows + "</div>" + warn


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


def qcard(q, text, your, your_txt, right, right_txt, kind="wrong"):
    mine = (
        '<span class="m">chhoda</span>'
        if your == "-"
        else "<b>(%s)</b> %s" % (_e(your), _e(your_txt))
    )
    cls = "ak-q sk" if kind == "skip" else "ak-q"
    return (
        '<div class="%s"><div class="qt">Q.%s %s</div><div class="you">Aapka jawab: %s</div>'
        '<div class="ans">Sahi jawab: <b>(%s)</b> %s</div></div>'
        % (cls, _e(q), _e(text), mine, _e(right), _e(right_txt))
    )

