# distro-blog-builder status

| | |
|---|---|
| Proof level | **unit-tested** (see [proof levels](https://github.com/SMC17/SMC17/blob/main/STANDARDS.md#proof-levels)) |
| Last verified | 2026-12-29, fresh clone, Linux x86_64, Zig 0.16.0 |
| Command | `zig build test --summary all` |
| Result | 61/61 tests passed |

Output contracts: `python3 tools/check_calendar.py` and
`python3 tools/check_sitemap.py`.

Known limits at this stack:

- Sitemap escaping is XML text escaping, not URL encoding. A slug with a
  space or `?` still reaches `<loc>` as that byte.
- A `--preview` build writes its sitemap under `public/preview/`, but every
  `<loc>` there is a live-site URL, including pages that are not live yet.
  Pre-existing and unchanged here; the live tree is not touched.
- Only a hand-committed `public/index.html` or `public/about.html` is listed
  when no template exists. Hand-committed pages at any other path are not.
- TOC ids are de-duplicated across the H2s `renderToc` generates. Ids
  elsewhere in the body (footnotes, hand-written HTML) are not inspected.

What comes next: [ROADMAP.md](ROADMAP.md) and the [open issues](https://github.com/SMC17/distro-blog-builder/issues).
