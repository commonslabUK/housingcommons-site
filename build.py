#!/usr/bin/env python3
"""Build the Stroud Housing Commons site into public/.

  content/*.yml      the words, edited through Pages CMS (the forms are set up in .pages.yml)
  src/pages/*.html   the structure of each page
  src/parts/*.html   pieces shared between pages
  src/layout.html    header, footer and the legal line
  src/assets/        styles, script and the two films
  art.py             pictures and icons, drawn as SVG

Run:  python build.py            build the site
      python build.py --check    list wording and set-up worth a second look

Templates use a small subset of the Handlebars syntax:

  {{title}}                      text from the content file, lightly formatted
  {{text|paras}}                 the same, as paragraphs (a blank line starts a new one)
  {{link|attr}}                  plain text, safe inside an HTML attribute
  {{#with hero}} ... {{/with}}   look inside one part of the content
  {{#each cards}} ... {{/each}}  repeat for each item: {{.}} is the item, {{@index}} its number
  {{#if intro}} ... {{else}} ... {{/if}}
  {{> card}}                     include src/parts/card.html
  {{icon:home}} {{spot:key}} {{scene:1}} {{room:1}} {{art:hero}} {{house:mini}}
                                 a picture; {{icon:@icon}} takes its name from the content
  {{@root.detail.col_what}}      reach back to the top of the page's content
  {{@site.name}}                 a value from content/site.yml

A name is looked up only in the part of the content the template is inside, so a
field left empty shows nothing and never borrows a value from elsewhere.

In any text an editor can write **bold**, *emphasis* and [link text](address).
{email}, {reviewed}, {name}, {legal_name}, {legal_form} and {press_contact} stand for
the facts in content/site.yml.
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
SRC, CONTENT, OUT = ROOT / "src", ROOT / "content", ROOT / "public"
sys.path.insert(0, str(ROOT))
import art  # noqa: E402

# The four layers, shallowest first; the menu; and the two lists of links in the footer.
LAYERS = ["index", "how-it-works", "finance", "model"]
MENU = ["how-it-works", "finance", "model", "tenants", "press", "about"]
FOOT = [LAYERS, ["tenants", "support", "press", "about", "legal"]]

# Facts in content/site.yml that show a highlighted "To confirm" note while they are empty.
TO_CONFIRM = {
    "legal_form": "legal form and registration number",
    "email": "contact email",
    "press_contact": "press contact name, email and phone",
}

SITE = {}


class Raw(str):
    """HTML made by the build, placed in a page as it is."""


def load(name):
    path = CONTENT / f"{name}.yml"
    data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else None
    return data if isinstance(data, dict) else {}


# --------------------------------------------------------------------------- text

LINK = re.compile(r'\[([^\]\n]+)\]\(([^)\s"]+)\)')
FACT = re.compile(r"\{(name|legal_name|legal_form|email|press_contact|reviewed)\}")


def fact(key):
    """A fact from Site settings, or a 'To confirm' mark while it is empty."""
    value = str(SITE.get(key) or "").strip()
    if not value:
        return f'<mark class="tbc">{TO_CONFIRM[key]}</mark>' if key in TO_CONFIRM else ""
    safe = html.escape(value)
    if key == "email":
        return f'<a href="mailto:{safe}">{safe}</a>'
    return safe.replace("\n", "<br>")


def smarten(text):
    """Typed quotes and apostrophes become curly ones."""
    text = re.sub(r"(?<=\w)'", "’", text)
    text = re.sub(r"'(?=\w)", "‘", text)
    text = text.replace("'", "’")
    text = re.sub(r'(^|[\s(\[])"', r"\1“", text)
    return text.replace('"', "”")


def inline(text):
    """One run of text: escaped, then **bold**, *emphasis*, [links](address) and {facts}."""
    if text is None or text == "":
        return ""
    if isinstance(text, Raw):
        return text
    links = []

    def keep(m):
        links.append(m)
        return f"\x00{len(links) - 1}\x00"

    def link(m):
        label, address = links[int(m.group(1))].groups()
        return f'<a href="{html.escape(address)}">{inline(label)}</a>'

    s = LINK.sub(keep, str(text).strip())
    s = smarten(html.escape(s, quote=False))
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    s = re.sub(r"\x00(\d+)\x00", link, s)
    s = FACT.sub(lambda m: fact(m.group(1)), s)
    return s.replace("\n", "<br>")


def paras(text):
    """Paragraphs separated by a blank line. Lines starting with > make a quotation."""
    out = []
    for block in re.split(r"\n[ \t]*\n", str(text or "").strip()):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        if all(line.startswith(">") for line in lines):
            quote = "\n".join(line[1:].strip() for line in lines)
            out.append(f"<blockquote>{inline(quote)}</blockquote>")
        else:
            out.append(f"<p>{inline(chr(10).join(lines))}</p>")
    return "\n".join(out)


# --------------------------------------------------------------------------- templates

TAG = re.compile(r"\{\{\s*(.+?)\s*\}\}")
ALONE = re.compile(r"(?m)^[ \t]*(\{\{\s*(?:[#/][^}]*|else)\s*\}\})[ \t]*\n")
PART = re.compile(r"\{\{>\s*([\w-]+)\s*\}\}")
PICTURE = re.compile(r"(\w+):(@?[\w.-]+)$")


def source(path):
    """A template's text, with {{> part}} includes filled in."""
    text = path.read_text(encoding="utf-8")
    text = PART.sub(lambda m: source(SRC / "parts" / f"{m.group(1)}.html").strip(), text)
    return ALONE.sub(r"\1", text)


def parse(text):
    """Template text as a tree: strings, ("tag", name) and (block, name, body, otherwise)."""
    root = []
    bodies, blocks, pos = [root], [], 0
    for m in TAG.finditer(text):
        bodies[-1].append(text[pos:m.start()])
        pos, tag = m.end(), m.group(1)
        if tag.startswith("#"):
            kind, _, name = tag[1:].partition(" ")
            block = (kind, name.strip(), [], [])
            bodies[-1].append(block)
            blocks.append(block)
            bodies.append(block[2])
        elif tag == "else":
            bodies[-1] = blocks[-1][3]
        elif tag.startswith("/"):
            blocks.pop()
            bodies.pop()
        else:
            bodies[-1].append(("tag", tag))
    bodies[-1].append(text[pos:])
    if blocks:
        raise ValueError(f"unclosed {{{{#{blocks[-1][0]} {blocks[-1][1]}}}}}")
    return root


def look(path, scopes):
    """Find a value. Scopes are the page's content, then each part the template has entered."""
    if path.startswith("@root."):
        value, keys = scopes[0], path[6:].split(".")
    elif path.startswith("@site."):
        value, keys = SITE, path[6:].split(".")
    elif path in (".", "@index", "@index0"):
        for scope in reversed(scopes):
            if isinstance(scope, dict) and path in scope:
                return scope[path]
        return None
    else:
        value, keys = scopes[-1], path.split(".")
    for key in keys:
        value = value.get(key) if isinstance(value, dict) else None
    return value


def render(nodes, scopes, pictures):
    out = []
    for node in nodes:
        if isinstance(node, str):
            out.append(node)
        elif node[0] == "tag":
            out.append(value(node[1], scopes, pictures))
        elif node[0] == "each":
            for i, item in enumerate(look(node[1], scopes) or []):
                inner = scopes + [{".": item, "@index": i + 1, "@index0": i}]
                if isinstance(item, dict):
                    inner.append(item)
                out.append(render(node[2], inner, pictures))
        elif node[0] == "if":
            out.append(render(node[2] if look(node[1], scopes) else node[3], scopes, pictures))
        elif node[0] == "with":
            inner = look(node[1], scopes)
            out.append(render(node[2], scopes + [inner if isinstance(inner, dict) else {}], pictures))
        else:
            raise ValueError(f"unknown block {{{{#{node[0]}}}}}")
    return "".join(out)


def value(tag, scopes, pictures):
    m = PICTURE.match(tag)
    if m and m.group(1) in pictures:
        arg = m.group(2)
        if arg.startswith("@"):
            arg = look(arg if arg in ("@index", "@index0") else arg[1:], scopes)
        return pictures[m.group(1)](arg)
    path, _, how = tag.partition("|")
    found = look(path.strip(), scopes)
    if how.strip() == "attr":
        return html.escape("" if found is None else str(found))
    if how.strip() == "paras":
        return paras(found)
    return inline(found)


# --------------------------------------------------------------------------- pictures

def number(value, top):
    try:
        return min(max(int(value), 1), top)
    except (TypeError, ValueError):
        return 1


def pictures_for(page):
    return {
        "art": lambda arg: {"hero": art.hero, "roof": art.roof, "mark": art.mark}[arg](),
        "scene": lambda arg: art.scene(number(arg, 6)),
        "room": lambda arg: art.room(number(arg, 4)),
        "spot": lambda arg: art.spot(str(arg or "doc")),
        "icon": lambda arg: art.icon(arg if arg in art.ICONS else "home"),
        "house": lambda arg: house(page, full=arg == "full"),
    }


# --------------------------------------------------------------------------- navigation

def page_name(stem):
    return html.escape(str((SITE.get("pages") or {}).get(stem.replace("-", "_"), stem)))


def label(key):
    return html.escape(str((SITE.get("labels") or {}).get(key, "")))


def layer(i, key):
    layers = SITE.get("layers") or []
    return html.escape(str(layers[i].get(key, ""))) if i < len(layers) else ""


def current(stem, page):
    return ' aria-current="page"' if stem == page else ""


def nav(page):
    items = "".join(
        f'<li><a href="{stem}.html"{current(stem, page)}>{page_name(stem)}</a></li>'
        for stem in MENU)
    return (f'<ul>{items}</ul>'
            f'<a class="btn" href="support.html"{current("support", page)}>{page_name("support")}</a>')


def house(page, full=False):
    """The four layers drawn as the floors of a house. full adds who each layer is for."""
    floors = []
    for i, stem in enumerate(LAYERS):
        if full:
            inner = (f'<span class="n">{label("layer")} {i + 1} · {layer(i, "time")}</span>'
                     f'<b>{page_name(stem)}</b>'
                     f'<span class="who">{layer(i, "who")}</span>{art.room(i + 1)}')
        else:
            inner = f'<span class="n">{i + 1}</span><b>{page_name(stem)}</b>'
        floors.append(f'<li class="floor floor--{i + 1}"><a href="{stem}.html"'
                      f'{current(stem, page)}>{inner}</a></li>')
    cls = "house" if full else "house house--mini"
    return (f'<nav class="{cls}" aria-label="Layers of detail">{art.roof()}'
            f'<ol>{"".join(floors)}</ol></nav>')


def deeper(page):
    """The links at the foot of a layer page: up a layer, and down to the next."""
    if page not in LAYERS:
        return ""
    i = LAYERS.index(page)
    parts = []
    if i > 0:
        parts.append(f'<a class="up" href="{LAYERS[i - 1]}.html">{art.icon("up")}'
                     f'<span>{label("up")}</span><b>{page_name(LAYERS[i - 1])}</b></a>')
    else:
        parts.append("<span></span>")
    if i < len(LAYERS) - 1:
        parts.append(f'<a class="down" href="{LAYERS[i + 1]}.html">{art.icon("down")}'
                     f'<span>{label("down")} · {layer(i + 1, "time").lower()}</span>'
                     f'<b>{page_name(LAYERS[i + 1])}</b></a>')
    else:
        parts.append(f'<a class="down" href="about.html#contact">{art.icon("doc")}'
                     f'<span>{label("deepest")}</span><b>{label("pack")}</b></a>')
    return ('<nav class="band deeper" aria-label="Next layer"><div class="wrap">'
            + "".join(parts) + "</div></nav>")


# --------------------------------------------------------------------------- the model street film

FILM = "how-the-commons-works.html"


def film_words():
    """The words on the model street film, from the How it works form, as the film reads them."""
    film = load("how-it-works").get("film") or {}

    def part(key):
        found = film.get(key)
        return {k: smarten(str(v)) for k, v in found.items() if v} if isinstance(found, dict) else {}

    words = {"captions": [smarten(str(line or "")) for line in film.get("captions") or []],
             "labels": part("labels"), "end": part("end"),
             "draft": bool(str(SITE.get("draft_note") or "").strip())}
    return json.dumps(words).replace("</", "<\\/")


# --------------------------------------------------------------------------- build

def build():
    SITE.clear()
    SITE.update(load("site"))
    layout = parse(source(SRC / "layout.html"))
    # Write in place: a preview server may be holding the folder open.
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SRC / "assets", OUT / "assets", dirs_exist_ok=True)
    film = OUT / "assets" / FILM
    film.write_text(film.read_text(encoding="utf-8").replace("/*words*/null", "/*words*/" + film_words(), 1),
                    encoding="utf-8", newline="\n")
    sources = sorted((SRC / "pages").glob("*.html"))
    for stale in OUT.glob("*.html"):
        if stale.stem not in {p.stem for p in sources}:
            stale.unlink()

    for path in sources:
        page = path.stem
        content = load(page)
        pictures = pictures_for(page)
        body = render(parse(source(path)), [content], pictures)
        title = str(content.get("title") or SITE.get("name", ""))
        frame = {
            "page": page,
            "title": title if page == "index" else f'{title} · {SITE.get("name", "")}',
            "description": content.get("description", ""),
            "nav": Raw(nav(page)),
            "content": Raw(body + deeper(page)),
            "foot": [{"links": [{"stem": stem, "name": Raw(page_name(stem))} for stem in group]}
                     for group in FOOT],
        }
        (OUT / f"{page}.html").write_text(render(layout, [frame], pictures),
                                          encoding="utf-8", newline="\n")
        print("built", f"{page}.html")


# --------------------------------------------------------------------------- check

# Wording the site's rules keep out (README, "Rules for the wording"). A word list, not a legal check.
WATCH = [
    (r"\bguarantee", "says 'guarantee'"),
    (r"risk[- ]free|safe investment|secure income|safe as houses", "promises safety"),
    (r"\bSSAS\b|\bSIPP\b|pension transfer", "names a pension route"),
    (r"invest (now|today)|register your interest|apply to invest|expressions? of interest", "invites investment"),
    (r"(return|yield|interest rate|rate of interest|payout|pays)[^.]{0,40}\d(\.\d+)?\s?%", "may state a rate"),
    (r"\d(\.\d+)?\s?%[^.]{0,25}(return|yield|interest|per annum)", "may state a rate"),
    (r"(better|higher|more) than (an? )?(annuit|savings|bank)|compared? (with|to) (an? )?(annuit|savings)", "compares with other products"),
    (r"(?<!register )(?<!registration )\b(is|are) a (registered )?charity\b", "says it is a charity"),
]


def strings(value, where):
    if isinstance(value, dict):
        for key, inner in value.items():
            yield from strings(inner, f"{where}.{key}")
    elif isinstance(value, list):
        for i, inner in enumerate(value, 1):
            yield from strings(inner, f"{where}[{i}]")
    elif isinstance(value, str):
        yield where, value


def unlisted(value, fields, where):
    """Keys in a content file that have no field in .pages.yml, so cannot be edited there."""
    if isinstance(value, list):
        for i, inner in enumerate(value, 1):
            yield from unlisted(inner, fields, f"{where}[{i}]")
    elif isinstance(value, dict):
        known = {f["name"]: f for f in fields}
        for key, inner in value.items():
            if key not in known:
                yield f"{where}.{key}"
            elif known[key].get("fields"):
                yield from unlisted(inner, known[key]["fields"], f"{where}.{key}")


def check():
    """Things an edit can get wrong without breaking the build. One line each."""
    notes = []
    config = yaml.safe_load((ROOT / ".pages.yml").read_text(encoding="utf-8"))
    for entry in config.get("content", []):
        path = ROOT / entry["path"]
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        notes += [f"{entry['path']}: {key} has no field in .pages.yml"
                  for key in unlisted(data, entry.get("fields", []), "")]
        for where, text in strings(data, ""):
            notes += [f"{entry['path']}: {where.lstrip('.')} {why}: {text[:90]!r}"
                      for pattern, why in WATCH if re.search(pattern, text, re.I)]
    listed = {entry["path"] for entry in config.get("content", [])}
    notes += [f"content/{p.name}: not listed in .pages.yml" for p in sorted(CONTENT.glob("*.yml"))
              if f"content/{p.name}" not in listed]
    print("\n".join(notes) if notes else "Nothing to look at.")
    return notes


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        build()
