Changelog
=========

All notable changes to this builder are recorded here. Pre-1.0; API and
flag surface may shift between minor versions.

Unreleased
----------

- `sitemap.xml` now lists the pages the build actually emits, and nothing
  else. The homepage and `/about.html` appear only when the site has them:
  `content/index.template.html` / `content/about.template.html`, or an
  existing `public/index.html` / `public/about.html` the builder leaves
  alone. A site with neither no longer advertises pages that return 404.
- The sitemap also covers the pages it used to skip: `/arc/*.html`, `/lab/`,
  `/objects/`, `/workshop/`, `/substrate/`, `/canon/` and the canon entries,
  with `lastmod` taken from each page's frontmatter date. The homepage leads;
  repeated paths are dropped.
- `tools/check_sitemap.py` (run in CI) asserts the sitemap's URL set equals
  the set of HTML pages under `public/`, on a site with optional templates,
  on one without, and on one serving a committed homepage.
- Sitemap `<loc>` and `<lastmod>` text is XML-escaped, the way the feeds
  already escape theirs. A post slug or site URL carrying `&` (or `<`) used
  to make `sitemap.xml` unparseable. `tools/check_sitemap.py` now builds a
  site whose post slug contains an ampersand (the site URL in that fixture is
  plain) and fails on a bare `&` or malformed XML; a unit test covers a site
  URL and a lastmod value that carry metacharacters. This is XML text
  escaping, not URL encoding: a slug containing a space or `?` still reaches
  `<loc>` as that byte.

v0.1.0 - 2026-05-28
-------------------

Initial canonical release. Extracted from `~/blog/tools/blog-builder/`
(the vendored CI copy) which is the more current of the two working
trees that previously held the source. The other tree
(`~/Work/lab/blog-builder/`) was strictly older: it lacked the
`/substrate/` route and the extended substrate frontmatter.

Capabilities at extraction time:

- Reads markdown (`.md`) and hand-curated HTML (`.html`) posts under
  `$BLOG_ROOT/content/posts/`.
- Renders per-post pages, `essays.html` index, RSS 2.0 feed,
  `sitemap.xml`, per-post `*.crosspost.txt` snippets.
- Renders section trees: `/lab/`, `/objects/`, `/workshop/`, `/canon/`,
  `/substrate/`.
- `/substrate/` route groups entries by `fm.lane` over the fixed lane
  vocabulary (`inference`, `validation`, `comms`, `editor`,
  `integration`, `research`) and emits per-project pages with
  quoted-word section markers per `SUBSTRATE_DISTRIBUTION_DESIGN.md`.
- `BLOG_TODAY` env var to force a deterministic "today" for date
  filtering.
- Sandboxed executor + block options module for fenced-code blocks
  (see `src/sandbox.zig`, `src/executor.zig`, `src/block_opts.zig`).

Code footprint at v0.1.0: ~4620 lines of Zig across 5 source files.

Minimum Zig: 0.16.0.
