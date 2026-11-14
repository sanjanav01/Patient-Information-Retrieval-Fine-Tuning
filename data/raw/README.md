# data/raw

One `.md` or `.txt` file per source page. Start each file with:

```
source: <publisher and page title>
url: <page URL>
```

then paste the page text, using `#` / `##` for the page's headings.

These files are not committed (see `.gitignore`); the URLs in `corpus.jsonl` and the
chunking script are enough to rebuild the corpus.

`sample_placeholder.md` is made-up filler that only proves the pipeline runs. Delete it
once real pages are in place.
