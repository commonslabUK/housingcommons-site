"""Design preview only: adds a heading-font switcher to the built pages in public/.

Run after build.py:   python build.py && python design/options.py
It changes nothing in src/. When a font is chosen, its values go into :root in
src/assets/site.css and the font link in src/layout.html, and this folder is deleted.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"

# key, name, Google Fonts family spec, CSS stack, weight, tracking, size correction, settings, note
FONTS = [
    ("young", "Young Serif", "Young+Serif", '"Young Serif", Rockwell, Georgia, serif', 400, "-.022em", 1, "normal",
     "The current one. Chunky and friendly. It comes in one weight only."),
    ("fraunces", "Fraunces", "Fraunces:opsz,wght,SOFT@9..144,400..700,0..100", '"Fraunces", Georgia, serif', 500, "-.028em", 1.02, '"SOFT" 100',
     "A soft, rounded serif with a hand-made feel. Lighter on the page, and it has a full range of weights."),
    ("alegreya", "Alegreya", "Alegreya:wght@500;700;800", '"Alegreya", Georgia, serif', 700, "-.012em", 1.1, "normal",
     "A bookish serif with the marks of a pen in it. Warm and literate."),
    ("besley", "Besley", "Besley:wght@500;600;700", '"Besley", Rockwell, Georgia, serif', 600, "-.03em", .95, "normal",
     "A sturdy slab serif in the Victorian Clarendon style. Solid and civic."),
    ("dmserif", "DM Serif Display", "DM+Serif+Display", '"DM Serif Display", Georgia, serif', 400, "-.012em", 1.04, "normal",
     "Crisp, with strong thick and thin strokes. More formal, closer to a newspaper."),
    ("instrument", "Instrument Serif", "Instrument+Serif", '"Instrument Serif", Georgia, serif', 400, "-.012em", 1.16, "normal",
     "Light and elegant. The airiest of the set, and the least sturdy at small sizes."),
    ("bricolage", "Bricolage Grotesque", "Bricolage+Grotesque:opsz,wght@12..96,500..800", '"Bricolage Grotesque", "Segoe UI", sans-serif', 700, "-.035em", .97, "normal",
     "The one sans-serif here: modern, friendly and plain-spoken."),
]

LINK = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
        + "&".join("family=" + f[2] for f in FONTS[1:]) + '&display=swap">')

RULES = "\n".join(
    f'[data-font="{k}"] {{ --display: {stack}; --display-weight: {w}; --display-tracking: {tr}; '
    f'--display-scale: {sc}; --display-settings: {st}; }}'
    for k, _, _, stack, w, tr, sc, st, _ in FONTS)

STYLE = """<style id="font-options-style">
""" + RULES + """
body { padding-bottom: 4.5rem; }
.fo-bar { position: fixed; left: 0; right: 0; bottom: 0; z-index: 50; display: flex; align-items: center; gap: .5rem .7rem;
  padding: .55rem .9rem; background: #08281F; color: #FFF8EA; font: 600 .86rem/1.2 "Atkinson Hyperlegible Next", system-ui, sans-serif;
  overflow-x: auto; white-space: nowrap; box-shadow: 0 -2px 14px #08281f40; }
.fo-bar b { font-weight: 700; flex: none; }
.fo-bar button { flex: none; font: inherit; color: inherit; background: transparent; border: 1.5px solid #4F7F72; border-radius: 999px;
  padding: .38rem .8rem; cursor: pointer; }
.fo-bar button[aria-pressed="true"] { background: #F9B281; border-color: #F9B281; color: #08281F; }
.fo-bar .fo-all { margin-left: auto; border-color: #FFF8EA; }
.fo-board { position: fixed; inset: 0 0 3.4rem 0; z-index: 49; overflow-y: auto; background: #FCFAF4; color: #0A2B22; padding: clamp(1rem, 3vw, 2rem); }
.fo-board[hidden] { display: none; }
.fo-board > h2 { font: 700 1.1rem/1.3 "Atkinson Hyperlegible Next", system-ui, sans-serif; letter-spacing: 0; margin: 0 0 1rem; }
.fo-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 30rem), 1fr)); gap: 1rem; }
.fo-panel { background: #FFFFFF; border: 1.5px solid #DAD3C2; border-radius: 16px; overflow: hidden; display: grid; grid-template-rows: auto 1fr; }
.fo-panel > header { display: flex; flex-wrap: wrap; align-items: baseline; gap: .2rem .8rem; padding: .7rem 1.1rem; background: #F3ECDD; font-size: .9rem; }
.fo-panel > header b { font-size: 1rem; }
.fo-panel > header span { color: #385149; flex: 1 1 14rem; }
.fo-panel > header button { font: 700 .85rem/1 inherit; color: #00674E; background: transparent; border: 1.5px solid currentColor; border-radius: 999px; padding: .35rem .75rem; cursor: pointer; }
.fo-sample { padding: 1.3rem 1.3rem 1.4rem; background: #D3E9E3; display: grid; gap: .9rem; align-content: start; }
.fo-sample h1 { font-size: calc(clamp(2.2rem, 4.4vw, 3.3rem) * var(--display-scale)); max-width: 13ch; }
.fo-sample h1 em { font-style: normal; color: #A7321B; }
.fo-sample h2 { font-size: calc(1.9rem * var(--display-scale)); }
.fo-low { background: #FCFAF4; padding: 1.1rem 1.3rem 1.3rem; display: grid; gap: .8rem; }
.fo-trio { display: flex; flex-wrap: wrap; gap: .3rem 1.6rem; }
.fo-trio span { font: var(--display-weight) 1.5rem/1.1 var(--display); letter-spacing: -.02em; font-variation-settings: var(--display-settings); }
.fo-low p { margin: 0; font-size: 1rem; color: #385149; max-width: 46ch; }
.fo-num { font-size: 2.6rem; letter-spacing: -.03em; font-variant-numeric: tabular-nums; }
</style>"""

EARLY = "<script>try{var f=localStorage.getItem('shc-font');if(f)document.documentElement.dataset.font=f}catch(e){}</script>"

SCRIPT = """<script id="font-options">
(function () {
  var FONTS = __FONTS__, KEY = 'shc-font', root = document.documentElement;
  var bar = document.createElement('div'); bar.className = 'fo-bar'; bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', 'Heading font');
  var board = document.createElement('div'); board.className = 'fo-board'; board.hidden = true;
  function current() { return root.dataset.font || 'young'; }
  function mark() {
    bar.querySelectorAll('button[data-k]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.k === current())); });
  }
  function use(k) {
    root.dataset.font = k; try { localStorage.setItem(KEY, k); } catch (e) {}
    mark(); window.dispatchEvent(new Event('resize'));
  }
  var html = '<b>Heading font</b>';
  FONTS.forEach(function (f) { html += '<button type="button" data-k="' + f[0] + '">' + f[1] + '</button>'; });
  html += '<button type="button" class="fo-all">Compare all</button>';
  bar.innerHTML = html;
  var panels = FONTS.map(function (f) {
    return '<section class="fo-panel" data-font="' + f[0] + '"><header><b>' + f[1] + '</b><span>' + f[2] + '</span>' +
      '<button type="button" data-k="' + f[0] + '">Try on the site</button></header><div>' +
      '<div class="fo-sample"><p class="kicker">Community land trust · Stroud, Gloucestershire</p>' +
      '<h1>Homes in Stroud, held in common <em>for good</em></h1></div>' +
      '<div class="fo-low"><h2>The idea, in three lines</h2>' +
      '<div class="fo-trio"><span>Bought once</span><span>Held securely</span><span>Let for less</span></div>' +
      '<p>We buy houses, keep them in community ownership and let them below the market rent to people who need a home.</p>' +
      '<span class="display fo-num">85–90% · 302 homes</span></div></div></section>';
  }).join('');
  board.innerHTML = '<h2>Seven heading fonts, same words. The text underneath stays in Atkinson Hyperlegible.</h2><div class="fo-grid">' + panels + '</div>';
  function toggle(show) {
    board.hidden = show === undefined ? !board.hidden : !show;
    bar.querySelector('.fo-all').textContent = board.hidden ? 'Compare all' : 'Back to the site';
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('.fo-bar button, .fo-board button'); if (!b) return;
    if (b.classList.contains('fo-all')) { toggle(); return; }
    use(b.dataset.k); if (b.closest('.fo-board')) toggle(false);
  });
  document.body.appendChild(board); document.body.appendChild(bar); mark();
  if (/[?&]compare/.test(location.search)) toggle(true);
})();
</script>"""


def main():
    data = json.dumps([[k, name, note] for k, name, _, _, _, _, _, _, note in FONTS], ensure_ascii=False)
    script = SCRIPT.replace("__FONTS__", data)
    n = 0
    for page in sorted(PUBLIC.glob("*.html")):
        if page.name.startswith("_"):
            continue
        s = page.read_text(encoding="utf-8")
        if 'id="font-options"' in s:
            continue
        s = s.replace("</head>", LINK + "\n" + STYLE + "\n" + EARLY + "\n</head>", 1)
        s = s.replace("</body>", script + "\n</body>", 1)
        page.write_text(s, encoding="utf-8", newline="\n")
        n += 1
    print(f"font options added to {n} pages")


if __name__ == "__main__":
    main()
