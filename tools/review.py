"""Build docs/review-juz-NN.html from data/review/juz-NN.json (a pre-attempt study sheet).

Called from build.py; returns the page file name, or None when the juz has no review data yet.
"""
import json, os, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = open(os.path.join(ROOT, "assets/quiz.css"), encoding="utf-8").read()
ZOOM = open(os.path.join(ROOT, "assets/zoom.js"), encoding="utf-8").read()
SYNC = open(os.path.join(ROOT, "assets/sync.js"), encoding="utf-8").read().replace("</", "<\\/")
try:
    FBCFG = json.dumps(json.load(open(os.path.join(ROOT, "assets/firebase-config.json"), encoding="utf-8")))
except FileNotFoundError:
    FBCFG = "null"

KINDS = {
    "lex": ("المعنى في السياق", "قد يُتوهَّم المعنى اللغوي المتبادر، والمختصر يفسرها بمعنى آخر في هذا الموضع."),
    "ref": ("تحديد المقصود", "من المراد بالكلمة أو الضمير أو الخطاب؟ احذر الأعم أو الأخص أو فئة قريبة في السياق."),
    "re": ("إعادة الصياغة", "عبارة المختصر في بيان الآية، وقد تشتبه بعبارات صحيحة في ذاتها لكنها ليست المراد هنا."),
}

TA = ("قد يوافق قولًا آخر", "تنبيه مخالف لعبارة المختصر في هذا الموضع، لكنه عُلِّم لاحتمال أن يوافق قولًا آخر في التفسير؛ فاحفظ قول المختصر.")

EXTRA_CSS = """
.rv-legend{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 4px}
.chip{border:1px solid var(--line);background:#fff;border-radius:999px;padding:4px 14px;font-size:14px;cursor:pointer;font-family:inherit}
.chip.on{background:var(--brand);border-color:var(--brand);color:#fff}
.kd{display:inline-block;font-size:12px;border-radius:999px;padding:1px 10px;margin-inline-start:6px;vertical-align:middle;font-weight:400}
.kd-lex{background:#fcf3dc;color:#7a5c12}.kd-ref{background:#e6eefa;color:#284a7a}.kd-re{background:#ecebef;color:#4b4b55}
.toc{columns:2;column-gap:28px;margin:6px 0 0;padding-inline-start:20px}
.toc li{break-inside:avoid;margin-bottom:2px}
.rv-sec{margin-top:22px}
.rv-sec h2{font-size:19px;color:var(--brand);margin:0 0 4px}
.rv-sec .rng{color:var(--muted);font-size:14px;margin-bottom:10px}
.rv-item{border-top:1px solid var(--line);padding:12px 0}
.rv-item:first-of-type{border-top:0}
.rv-h{font-weight:700}
.rv-h .ref{color:var(--muted);font-weight:400;font-size:14px;margin-inline-start:8px}
.rv-w{font-family:"Amiri",serif;font-size:20px;color:var(--brand)}
.rv-m{margin-top:4px}
.rv-t{margin-top:6px;background:var(--bad-bg);color:var(--bad);border-radius:6px;padding:6px 12px;font-size:15px}
.rv-ta{margin-top:6px;background:#fff4e0;color:#7a4a00;border:1px dashed #e0b366;border-radius:6px;padding:6px 12px;font-size:15px}
.rv-ta small{display:inline-block;background:#f5dca8;border-radius:999px;padding:0 8px;margin-inline-end:6px;font-size:12px}
.chip-ta.on{background:#b07400;border-color:#b07400}
.rv-opt{font-size:14px;color:var(--muted);margin-top:6px}
body.no-ta .rv-ta{display:none}
.rep{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px;margin-top:10px}
.rep>div{background:var(--brand-soft);border-radius:8px;padding:10px 14px}
.rep b{font-family:"Amiri",serif;font-size:19px;color:var(--brand)}
.rep ul{margin:4px 0 0;padding-inline-start:18px;font-size:15px}
.fold>summary{cursor:pointer;list-style:none;display:flex;align-items:center;gap:8px}
.fold>summary::-webkit-details-marker{display:none}
.fold>summary::before{content:"◀";font-size:13px;color:var(--brand);transition:transform .15s}
.fold[open]>summary::before{transform:rotate(-90deg)}
.fold>summary h2{margin:0}
.fold>.rng{margin-top:6px}
.fw details{border-top:1px solid var(--line);padding:8px 0}
.fw summary{cursor:pointer;font-weight:700;color:var(--brand)}
.fw ul{margin:6px 0 0;padding-inline-start:22px}
.fw li{margin-bottom:3px}
.btn-done{background:#fff;border:1px solid #2f6b3a;color:#2f6b3a}
.btn-done.on{background:#e3f1e5}
.cta{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:22px}
@media (max-width:640px){.toc{columns:1}.rv-w{font-size:18px}}
"""

PAGE = """<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Amiri&family=Tajawal:wght@400;700&display=swap" rel="stylesheet">
<style>{css}{extra}</style>
<script>{zoom}</script></head>
<body>
<div class="topbar"><span class="t"><span class="tl">مراجعة محتوى الجزء — </span>الجزء {j}</span><a href="{quiz}">الاختبار</a><a href="index.html">الرئيسية</a></div>
<div class="wrap">
<div class="crumbs"><a href="index.html">الصفحة الرئيسية</a> / <a href="{quiz}">{qtitle}</a> / مراجعة المحتوى</div>
{body}
</div>
<script>window.FIREBASE_CFG = {fbcfg};</script>
<script>{sync}</script>
<script>
(function () {{
  var J = "{jid}", M = window.MSync, AR_M = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"];
  function paint() {{
    var t = M ? M.reviewed(J) : 0, d = t ? new Date(t) : null;
    document.querySelectorAll('.btn-done').forEach(function (b) {{
      b.classList.toggle('on', !!t);
      b.textContent = t ? "✔️ راجعتَ هذا الجزء (" + d.getDate() + " " + AR_M[d.getMonth()] + ") — إلغاء التحديد" : "✅ تحديد الجزء كمُراجَع";
    }});
  }}
  document.querySelectorAll('.btn-done').forEach(function (b) {{
    b.onclick = function () {{ if (M) {{ M.setReviewed(J, !M.reviewed(J)); paint(); }} }};
  }});
  window.addEventListener('msync-changed', paint); window.addEventListener('storage', paint);
  paint();
}})();
document.querySelectorAll('.chip').forEach(function (c) {{
  c.onclick = function () {{
    document.querySelectorAll('.chip').forEach(function (x) {{ x.classList.toggle('on', x === c); }});
    var k = c.dataset.k;
    document.querySelectorAll('.rv-item').forEach(function (it) {{ it.style.display = (!k || it.dataset.k === k || (k === 'ta' && it.dataset.ta)) ? '' : 'none'; }});
    document.querySelectorAll('.rv-sec').forEach(function (s) {{
      s.style.display = [].some.call(s.querySelectorAll('.rv-item'), function (it) {{ return it.style.display !== 'none'; }}) ? '' : 'none';
    }});
  }};
}});
function openFold() {{ var t = location.hash && document.querySelector(location.hash); if (t && t.tagName === 'DETAILS') t.open = true; }}
window.addEventListener('hashchange', openFold); openFold();
var tg = document.getElementById('show-ta');
if (tg) tg.onchange = function () {{
  document.body.classList.toggle('no-ta', !tg.checked);
  var c = document.querySelector('.chip-ta');
  if (c) {{ c.style.display = tg.checked ? '' : 'none'; if (!tg.checked && c.classList.contains('on')) document.querySelector('.chip').click(); }}
}};
</script>
</body></html>"""

e = html.escape


def build_review(j, quiz_title):
    p = os.path.join(ROOT, "data", "review", f"juz-{j:02d}.json")
    if not os.path.exists(p):
        return None
    d = json.load(open(p, encoding="utf-8"))
    quiz = f"juz-{j:02d}.html"
    secs = d["sections"]
    n = sum(len(s["items"]) for s in secs)
    nf = sum(len(f["items"]) for f in d["fawaed"])
    nta = sum(1 for s in secs for it in s["items"] if it.get("ta"))

    head = (f"<div class='card'><h1 class='qtitle'>مراجعة محتوى الجزء {j} قبل المحاولة</h1>"
            f"<div class='notice'>{e(d['intro'])}</div>"
            f"<p style='margin:0'>في هذه الصفحة <b>{n}</b> موضعًا من المعاني التي يكثر فيها الالتباس، ثم ملخص <b>{nf}</b> فائدة من فوائد الآيات. "
            "اقرأ المعنى كما في المختصر، وانتبه للسطر الأحمر: هو المعنى الذي قد يسبق إلى الذهن وليس مراد المختصر في هذا الموضع.</p>"
            "<div class='rv-legend'><button class='chip on' data-k=''>الكل</button>"
            + "".join(f"<button class='chip' data-k='{k}' title='{e(v[1])}'>{e(v[0])}</button>" for k, v in KINDS.items())
            + (f"<button class='chip chip-ta' data-k='ta' title='{e(TA[1])}'>{e(TA[0])} ({nta})</button>" if nta else "")
            + "</div>"
            + (f"<div class='rv-opt'><label><input type='checkbox' id='show-ta' checked> إظهار تنبيهات «{e(TA[0])}» ({nta})</label> — {e(TA[1])}</div>" if nta else "")
            + "<ol class='toc'>" + "".join(f"<li><a href='#s{i}'>{e(s['title'])}</a> <small style='color:var(--muted)'>({e(s['range'])})</small></li>" for i, s in enumerate(secs))
            + "<li><a href='#rep'>كلمات تتكرر بمعانٍ مختلفة</a></li><li><a href='#fw'>ملخص فوائد الجزء</a></li></ol>"
            "<div class='cta'><a class='btn btn-primary' href='" + quiz + "'>الانتقال إلى الاختبار</a> <button class='btn btn-done'>✅ تحديد الجزء كمُراجَع</button></div></div>")

    body = [head]
    for i, s in enumerate(secs):
        items = []
        for it in s["items"]:
            k = it.get("k", "re")
            items.append(
                f"<div class='rv-item' data-k='{k}'" + (" data-ta='1'" if it.get("ta") else "") + ">"
                f"<div class='rv-h'><span class='rv-w'>﴿{e(it['w'])}﴾</span>"
                f"<span class='ref'>[{e(it['r'])}]</span><span class='kd kd-{k}'>{e(KINDS[k][0])}</span></div>"
                f"<div class='rv-m'>{e(it['m'])}</div>"
                + (f"<div class='rv-t'>⚠️ لا تخلط: {e(it['t'])}</div>" if it.get("t") else "")
                + (f"<div class='rv-ta'><small>{e(TA[0])}</small>⚠️ لا تخلط: {e(it['ta'])}</div>" if it.get("ta") else "") + "</div>")
        body.append(f"<div class='card rv-sec' id='s{i}'><h2>{e(s['title'])}</h2><div class='rng'>{e(s['range'])}</div>{''.join(items)}</div>")

    body.append("<details class='card rv-sec fold' id='rep'><summary><h2>كلمات تتكرر بمعانٍ مختلفة</h2></summary>"
                "<div class='rng'>الكلمة نفسها قد يفسرها المختصر بمعنى مختلف بحسب موضعها؛ فلا تنقل معنى موضع إلى آخر.</div><div class='rep'>"
                + "".join(f"<div><b>{e(r['w'])}</b><ul>" + "".join(f"<li>{e(x)}</li>" for x in r["notes"]) + "</ul></div>" for r in d["repeats"])
                + "</div></details>")

    body.append("<details class='card rv-sec fw fold' id='fw'><summary><h2>ملخص فوائد الجزء</h2></summary>"
                "<div class='rng'>فوائد المختصر لصفحات الجزء، مختصرة ومرتبة بحسب صفحة المصحف.</div>"
                + "".join(f"<details open><summary>الصفحة {e(f['p'])}</summary><ul>" + "".join(f"<li>{e(x)}</li>" for x in f["items"]) + "</ul></details>" for f in d["fawaed"])
                + "</details>")
    body.append("<div class='cta'><button class='btn btn-done'>✅ تحديد الجزء كمُراجَع</button> <a class='btn btn-primary' href='" + quiz + "'>الانتقال إلى الاختبار</a> <a class='btn btn-secondary' href='#'>العودة إلى الأعلى</a></div>")
    body.append("<p class='center' style='color:var(--muted);font-size:13px;margin-top:18px'>المصدر: المختصر في تفسير القرآن الكريم.</p>")

    out = PAGE.format(title=e(f"مراجعة محتوى الجزء {j} — {quiz_title}"), css=CSS, extra=EXTRA_CSS, zoom=ZOOM,
                      j=j, quiz=quiz, qtitle=e(quiz_title), body="".join(body),
                      fbcfg=FBCFG, sync=SYNC, jid=f"juz-{j:02d}")
    name = f"review-juz-{j:02d}.html"
    open(os.path.join(ROOT, "docs", name), "w", encoding="utf-8").write(out)
    return name
