"""Build the public Pages artifact from index.html with the Python standard library."""
from html import escape, unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist"
ORIGIN = "https://physbooth.github.io"

# The keys are existing section IDs. In particular, #docs is the quick start.
ENTRIES = {
    "home": {"path": "/"},
    "scene": {
        "path": "/scenes/",
        "title": "Explore 50 Calibrated 3D Scenes — PhysBooth",
        "description": "Explore 360° views of 50 radiometrically calibrated scenes. Compare day and night lighting, choose a viewpoint and open it in the PhysBooth Python SDK.",
    },
    "guides": {
        "path": "/guides/",
        "title": "Camera Manual and Photography Agent Guides — PhysBooth",
        "description": "Learn how to frame, focus and light a photograph in PhysBooth. Follow the camera manual or connect a planner using the Python SDK.",
    },
    "docs": {
        "path": "/quickstart/",
        "title": "PhysBooth Quick Start — Take Your First Photo in Python",
        "description": "Install PhysBooth, set up Blender and the starter scenes, and photograph XBot on a subway platform. Try studio lighting and run a minimal Python planner.",
    },
    "ref-session": {
        "path": "/docs/",
        "title": "PhysBooth Python SDK Reference — Sessions and Controls",
        "description": "Look up PhysBooth session parameters, camera and lens profiles, lighting equipment, actor controls, planner actions and replay settings.",
    },
}


class Sections(HTMLParser):
    """Find complete outer sections without reserializing SVGs or code examples."""
    def __init__(self, source):
        super().__init__()
        self.offsets = [0] + [m.end() for m in re.finditer(r"\n", source)]
        self.depth = 0
        self.sections = {}
        self.feed(source)
        self.close()
        if self.depth or not ENTRIES.keys() <= self.sections.keys():
            raise ValueError("Missing or unbalanced page sections")

    def position(self):
        line, column = self.getpos()
        return self.offsets[line - 1] + column

    def handle_starttag(self, tag, attrs):
        if tag == "section":
            if not self.depth:
                self.key = dict(attrs)["id"]
                self.start = self.position()
            self.depth += 1

    def handle_endtag(self, tag):
        if tag == "section":
            self.depth -= 1
            if not self.depth:
                if self.key in self.sections:
                    raise ValueError(f"Duplicate section {self.key}")
                self.sections[self.key] = self.start, self.position() + len("</section>")


def prepare(source):
    # Absolute asset paths keep fragment-only SVG references local to each document.
    source = re.sub(r'\b(src|data-full|href)="(?=assets/|scenes/|fonts/|[\w.-]+\.(?:js|css)\b|\?)',
                    r'\1="/', source)
    source = re.sub(r'\bsrcset="([^"]+)"',
                    lambda m: m[0].replace("assets/", "/assets/"), source)
    for key, entry in ENTRIES.items():
        source = source.replace(f'href="#{key}"', f'href="{entry["path"]}" data-page="{key}"')
    return source


def render(source, sections, entries, key):
    entry = entries[key]
    url = ORIGIN + entry["path"]
    start, end = sections[key]
    first = source.index("<main>") + len("<main>")
    last = source.index("</main>")
    active = source[start:end].replace(" hidden", "", 1) if key != "home" else source[start:end]

    # Only the requested page is live HTML without JavaScript. Restore the rest
    # before the deferred scripts run so the existing controls keep their state.
    def deferred(markup):
        if not markup.strip():
            return markup
        return '<template data-pages>' + markup + '</template>'

    if not first <= start < end <= last:
        raise ValueError(f"{key} must be inside main")
    before = source[first:start].replace('<section id="home"', '<section id="home" hidden', 1)
    page = (source[:first] + deferred(before) + active + deferred(source[end:last])
            + source[last:].replace("</main>", """</main>
<script>
  for (const group of document.querySelectorAll('main > template[data-pages]')) {
    group.replaceWith(group.content);
  }
</script>""", 1))
    nav = "guides" if key == "docs" else key
    header, links = page.split('<nav id="nav"', 1)
    links = links.replace(' aria-current="page"', '', 1)
    links = links.replace(f'data-page="{nav}"', f'data-page="{nav}" aria-current="page"', 1)
    page = header + '<nav id="nav"' + links
    head, rest = page.split("</head>", 1)
    head = re.sub(r"<title>.*?</title>", lambda _: "<title>" + escape(entry["title"]) + "</title>", head)
    for name, value in {
        "description": entry["description"], "og:url": url,
        "og:title": entry["shareTitle"], "twitter:title": entry["shareTitle"],
        "og:description": entry["shareDescription"], "twitter:description": entry["shareDescription"],
    }.items():
        head, count = re.subn(r'(<meta (?:name|property)="' + re.escape(name) + r'" content=")[^"]*"',
                              lambda m: m[1] + escape(value) + '"', head)
        if count != 1:
            raise ValueError(f"Expected one {name} tag")
    schema = {
        "@context": "https://schema.org", "@type": "WebSite" if key == "home" else "WebPage",
        "name": "PhysBooth" if key == "home" else entry["title"],
        "url": url, "description": entry["description"],
    }
    if key != "home":
        schema["isPartOf"] = {"@type": "WebSite", "name": "PhysBooth", "url": ORIGIN + "/"}
    head += f'  <link rel="canonical" href="{url}">\n'
    for mime, data in [("ld+json", schema), ("json", entries)]:
        value = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
        ident = "page-schema" if mime == "ld+json" else "page-entries"
        head += f'  <script id="{ident}" type="application/{mime}">{value}</script>\n'
    return head + "</head>" + rest


def build():
    source = prepare((ROOT / "index.html").read_text(encoding="utf-8"))
    sections = Sections(source).sections
    entries = {k: dict(v) for k, v in ENTRIES.items()}
    def content(name):
        return unescape(re.search(r'<meta (?:name|property)="' + name + r'" content="([^"]+)"', source)[1])
    entries["home"].update(title=unescape(re.search(r"<title>(.*?)</title>", source)[1]),
                           description=content("description"), shareTitle=content("og:title"),
                           shareDescription=content("og:description"))
    for entry in entries.values():
        entry.setdefault("shareTitle", entry["title"])
        entry.setdefault("shareDescription", entry["description"])
    # Publish only tracked runtime files. Never copy development exports or secrets.
    files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    for name in filter(None, files):
        path = Path(name)
        if not (path.parts[0] in {"assets", "scenes", "fonts"} or
                name in {"actions.json", ".nojekyll", "google4cd07c61d4de575a.html"} or
                (len(path.parts) == 1 and path.suffix in {".css", ".js"})):
            continue
        if (ROOT / path).is_symlink():
            raise ValueError(f"Unexpected asset symlink: {path}")
        (OUT / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / path, OUT / path)
    urls = []
    for key, entry in entries.items():
        directory = OUT / entry["path"].strip("/")
        directory.mkdir(parents=True, exist_ok=True)
        html = render(source, sections, entries, key)
        (directory / "index.html").write_text(html, encoding="utf-8")
        urls.append(f'  <url><loc>{ORIGIN}{entry["path"]}</loc></url>')
        print(entry["path"], entry["title"])
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">', *urls, '</urlset>', '']
    (OUT / "sitemap.xml").write_text("\n".join(sitemap), encoding="utf-8")


if __name__ == "__main__":
    build()
