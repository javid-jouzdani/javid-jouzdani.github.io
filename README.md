# javid-jouzdani.github.io

Personal portfolio of Javid Jouzdani, served by GitHub Pages at https://javid-jouzdani.github.io/.

Plain static HTML and CSS. GitHub Pages serves the files as they are, with no CI build.

- Case studies live in `projects.toml`. Run `python build.py` (Python 3.11+, standard library
  only) to regenerate `projects/*.html` and the Featured work cards in `index.html`, then
  commit the output.
- Edit everything else in `index.html` and `styles.css` directly. Don't edit the generated
  project pages or the text between the `cards:start` and `cards:end` markers.

Preview locally:

```bash
python -m http.server 8000
# open http://localhost:8000
```

The content is curated by hand from a private career fact base. Only public-safe, substantiated
claims are published, and client names and confidential details are left out.
