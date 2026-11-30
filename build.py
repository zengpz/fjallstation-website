# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown>=3.5", "pyarrow"]
# ///
"""Build the Fjällstation website.

The home page is home.md of this folder, and each file in pages/ is one more
page. From the fjallstation repository come the table of the three calls (the
README) and the example data of the package: on the home page the table becomes
one row, and a click on a call shows the example data.

The built pages go to docs/, because GitHub Pages serves that folder of the
main branch. So commit docs/ with each change.

    python3 build.py                      # reads ../fjallstation, writes docs/
    python3 build.py --repo <folder>      # another copy of the repository
"""

import argparse
import html
import json
import re
import shutil
from pathlib import Path
from xml.etree.ElementTree import Element

import markdown
import pyarrow.parquet as parquet
from markdown.extensions import Extension
from markdown.inlinepatterns import InlineProcessor

HERE = Path(__file__).parent
GITHUB = "https://github.com/zengpz/fjallstation"
PYPI = "https://pypi.org/project/fjallstation/"

BACK = '<p><a href="index.html">← Back</a></p>'


class PlainAddress(InlineProcessor):
    """A web address that stands in the text becomes a link, as on GitHub."""

    def handleMatch(self, m, data):
        link = Element("a", href=m.group(0))
        link.text = markdown.util.AtomicString(m.group(0))
        return link, m.start(0), m.end(0)


class PlainAddresses(Extension):
    def extendMarkdown(self, md):
        # After code and written links (lower priority), so those stay as they are.
        md.inlinePatterns.register(PlainAddress(r"https?://[^\s<>]*[^\s<>.,;:!?)\]]", md), "plain_address", 50)


def to_html(text: str) -> str:
    """Markdown to HTML."""
    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "toc", "smarty", PlainAddresses()],
        extension_configs={"smarty": {"smart_dashes": False, "smart_ellipses": False}},
    )
    # A wide table scrolls in its own box on a small screen.
    return body.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")


def title_of(text: str) -> str:
    """The first heading of a Markdown file."""
    return re.search(r"^# (.+)$", text, flags=re.M).group(1).strip()


def first_sentence(body: str) -> str:
    """The first sentence of a page as plain text, for the description of the page. A motto in italics does not count."""
    paragraph = re.search(r"<p>(?!<em>)(.*?)</p>", body, flags=re.S).group(1)
    text = html.unescape(re.sub(r"<[^>]+>", "", paragraph)).strip()
    sentence = re.match(r".+?[.!?](?=\s|$)", text, flags=re.S)
    return sentence.group(0) if sentence else text


def part(name: str, data) -> str:
    """A piece of HTML from the folder parts/, with its data as JSON for the script of the piece."""
    stored = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return (HERE / "parts" / name).read_text(encoding="utf-8").replace("{{data}}", stored)


def rows(repo: Path, pattern: str) -> list[dict]:
    """The rows of the example data of the package, for the sets that match the pattern."""
    folder = repo / "src/fjallstation/example/fardkost"
    return [row for path in sorted(folder.glob(pattern)) for row in parquet.read_table(path).to_pylist()]


def examples(repo: Path) -> dict:
    """The example data for the row of the calls. Of each row: its id and the text that the call gives."""
    # "shows" is how the code of a user reads the data. A part of a row is a pair: a label (or none) and a text.
    return {
        "corpus": {
            "shows": 'doc["text"]',
            "rows": [{"id": row["id"], "parts": [["", row["text"]]]} for row in rows(repo, "corpus/*/part-*.parquet")],
        },
        "instruct": {
            "shows": 'row["messages"]',
            "rows": [
                {"id": row["id"], "parts": [[message["role"], message["content"]] for message in row["messages"]]}
                for row in rows(repo, "instruct/*/part-*.parquet")
            ],
        },
        "env": {
            "shows": "task.prompt",
            "rows": [
                {"id": row["id"], "parts": [["", row["prompt"]]]} for row in rows(repo, "env/tasks*/part-*.parquet")
            ],
        },
    }


def calls_in_a_row(readme: str, data: dict) -> str:
    """The table of the calls in the README, as one row. Each call is a button that shows its example data."""
    table = re.search(r'<div class="table"><table>.*?</table></div>', readme, flags=re.S)
    calls = re.findall(
        r"<tr>\s*<td>(<code>fjallstation\.(\w+)\(\)</code>)</td>\s*<td>(.*?)</td>\s*</tr>",
        table.group(0) if table else "",
        flags=re.S,
    )
    if {name.lower() for _, name, _ in calls} != set(data):
        raise SystemExit("README.md: the first table must be the table of the calls Corpus(), Instruct() and Env()")
    figures = "\n".join(
        f'  <figure>\n    <button type="button" data-part="{name.lower()}" aria-expanded="false"'
        f' aria-controls="example">{code}</button>\n    <figcaption>{text}</figcaption>\n  </figure>'
        for code, name, text in calls
    )
    return f'<div class="calls">\n{figures}\n</div>\n' + part("example.html", data)


def build(repo: Path, out: Path) -> None:
    template = (HERE / "template.html").read_text(encoding="utf-8")
    home = (HERE / "home.md").read_text(encoding="utf-8")
    name = title_of(home)
    pages = {path.stem: path.read_text(encoding="utf-8") for path in sorted((HERE / "pages").glob("*.md"))}

    # The line of links at the foot: the pages in the order of their names, the contact page last.
    foot = [(f"{stem}.html", title_of(text)) for stem, text in pages.items()]
    last = [link for link in foot if link[0] == "contact.html"]
    links = [("index.html", "Home")] + [link for link in foot if link not in last]
    links += [(GITHUB, "GitHub"), (PYPI, "PyPI")] + last
    nav = "&nbsp;·\n      ".join(f'<a href="{href}">{html.escape(label)}</a>' for href, label in links)

    def write(file: str, kind: str, title: str, description: str, body: str) -> None:
        page = template
        for key, value in {
            "kind": kind,
            "title": html.escape(title),
            "description": html.escape(description, quote=True),
            "body": body,
            "nav": nav,
        }.items():
            page = page.replace("{{" + key + "}}", value)
        (out / file).write_text(page, encoding="utf-8")
        print("wrote", out / file)

    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(HERE / "static", out)

    # The home page. The calls with what you get are the same facts as in the README, so they come from the
    # README. home.md has the mark <!-- calls --> for them.
    readme = to_html((repo / "README.md").read_text(encoding="utf-8"))
    home_body = to_html(home)
    if home_body.count("<!-- calls -->") != 1:
        raise SystemExit("home.md: the mark <!-- calls --> must be there one time")
    home_body = home_body.replace("<!-- calls -->", calls_in_a_row(readme, examples(repo)))
    write("index.html", "home", name, first_sentence(home_body), home_body)

    for stem, text in pages.items():
        body = to_html(text)
        write(f"{stem}.html", "page", f"{title_of(text)} – {name}", first_sentence(body), body + "\n" + BACK)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", type=Path, default=HERE.parent / "fjallstation", help="the fjallstation repository")
    parser.add_argument("--out", type=Path, default=HERE / "docs", help="the folder for the built pages")
    args = parser.parse_args()
    build(args.repo, args.out)
