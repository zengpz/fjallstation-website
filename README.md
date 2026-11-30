# Fjällstation website

The website of [Fjällstation](https://github.com/zengpz/fjallstation): <https://zengpz.github.io/fjallstation-website/>

The look follows [mechanize.work](https://www.mechanize.work/).

## Change the site

`home.md` is the home page. Each file in `pages/` is one more page.

```bash
python3 build.py                                # writes docs/
python3 -m http.server --directory docs 8050    # look at it: http://localhost:8050
```

The build needs the `fjallstation` repository in the folder beside this one, and the Python packages `markdown` and `pyarrow`.

To publish, commit with `docs/` and push. GitHub Pages serves `docs/`.
