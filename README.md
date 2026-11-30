# Fjällstation website

The website of [Fjällstation](https://github.com/zengpz/fjallstation).

The pages are plain: the type and the colours of the browser, one narrow column, links in a line at the foot. The look follows [mechanize.work](https://www.mechanize.work/).

## Where the content comes from

| Page | Source |
|---|---|
| `index.html`, the home page | `home.md` in this folder |
| `<name>.html`, one more page | `pages/<name>.md` in this folder |
| on the home page: the three calls | the table of the calls in `README.md` of the fjallstation repository |
| on the home page: the example data | the example data of the package, `src/fjallstation/example/fardkost/` in the repository |

The website has its own short text. It is not a copy of the README and the documents of the repository: those tell a user every detail, and the website shows what the project is. Each page in `pages/` ends with a link to its full documents on GitHub.

- `pages/data.md` is the short form of the data document.
- `pages/episode.md` is one page for the two documents about `Env()`: the episode and the verifiable reward.
- `pages/contact.md` is the contact page. Its link is the last one at the foot of each page. A click shows the email address (`static/contact.js`); the page holds the address in two parts, so a program that collects addresses does not find it.

When a document of the repository changes, check its page here by hand.

The calls with what you get are the same facts as in the README, so the build takes them from the README. `home.md` has the mark `<!-- calls -->` for them. The table becomes one row. A click on a call shows its example data below the row: the texts of `Corpus()`, the chats of `Instruct()` and the task texts of `Env()`. The arrows go through the five examples of each. A second click on the call closes the box.

`build.py` stops with a message when the README does not have the table of the calls, or when `home.md` does not have the mark.

## Build

```bash
python3 build.py                    # reads ../fjallstation, writes docs/
python3 build.py --repo <folder>    # another copy of the repository
```

Build again after a change of `home.md`, of a page in `pages/`, or of the repository (the README, the example data). A new file in `pages/` becomes a new page and a new link at the foot of each page.

The script needs Python 3.10 or later and the packages `markdown` and `pyarrow`. With uv, `uv run build.py` installs them for the run.

## Look at the result

```bash
python3 -m http.server --directory docs 8050    # then open http://localhost:8050
```

You can also open `docs/index.html` in a browser. The links between the pages are relative, so the pages work from a folder, from a domain, and from a path below a domain.

## Files

| File | Content |
|---|---|
| `home.md` | the text of the home page |
| `pages/` | the text of the other pages |
| `build.py` | Markdown to pages: the line of links at the foot, the row of the calls with the example data |
| `template.html` | the frame of each page |
| `parts/` | the HTML of the box for the example data |
| `static/style.css` | the style |
| `static/examples.js` | the row of the calls: a click on a call shows its example data, and the text comes in step by step |
| `static/contact.js` | the contact page: a click shows the email address |
| `static/favicon.svg` | the icon |
| `static/.nojekyll` | an empty file: GitHub Pages serves the files as they are |
| `docs/` | the built website; `build.py` makes this folder again at each run |

The folder `docs/` is the complete website. A host for static files needs this folder only.

## Publish

The website is at <https://zengpz.github.io/fjallstation-website/>. GitHub Pages serves the folder `docs/` of the branch `main` (repository settings: Pages, "Deploy from a branch", `main`, `/docs`).

To publish a change: build, commit (with `docs/`), push.

```bash
python3 build.py
git add -A
git commit -m "<what changed>"
git push
```
