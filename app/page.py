"""The first page: what this API is and what it answers, read from the API itself. Programs get the same as JSON."""

import os
from html import escape
from pathlib import Path
from string import Template

here = Path(__file__).parent
page = Template((here / "page.html").read_text())
brand = (here / "brand.css").read_text()

def draw(project, api):
    routes = "\n".join(
        f'<li><a href="/docs#/{(does.get("tags") or ["default"])[0]}/{does["operationId"]}"><span class="verb {verb}">{verb.upper()}</span>'
        f'<code>{escape(path)}</code><span class="does">{escape(does.get("summary", ""))}</span></a></li>'
        for path, verbs in api["paths"].items()
        for verb, does in verbs.items()
        if path != "/"
    )
    return page.substitute(
        title=escape(project["title"]),
        about=escape(project["about"]),
        letter=escape(project["title"][0]),
        hue=int(project["hue"]),
        address=escape(os.environ.get("PUBLIC_URL") or "http://localhost:8080"),
        routes=routes,
        brand=brand,
    )
