#!/usr/bin/env python3
"""Assert sitemap.xml lists exactly the pages the build emits.

Builds throwaway sites from the compiled binary: one with no optional
templates, one with them, one serving a committed homepage, and one served
from a path prefix whose post slug carries a character XML must escape. In
each, the sitemap's <loc> set must equal the set of HTML pages actually
written under public/. (The site URL is never escaped by this harness; a unit
test covers that case.)
"""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

SITE = "https://example.invalid"
# A site served from a path prefix. The ampersand is in the post slug only:
# AMP_SITE itself carries no XML metacharacter.
PREFIX_SITE = "https://example.invalid/blog"
AMP_POST = "p&l-basics"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}

POSTS = [
    ("hello", "2026-11-01", False, "Hello"),
    ("lineage-44-kenneth-forbus", "2026-11-05", False, "Kenneth Forbus"),
    ("draft-note", "2026-11-06", True, "Draft note"),
    ("future-note", "2027-06-01", False, "Future note"),
]


def write_site(root: Path, templates: bool) -> None:
    posts = root / "content/posts"
    posts.mkdir(parents=True)
    for slug, date, draft, title in POSTS:
        (posts / (slug + ".md")).write_text(
            f"---\ntitle: {title}\ndate: {date}\ndraft: {str(draft).lower()}\n"
            f"summary: Sitemap fixture\n---\n\nBody for {slug}.\n")
    if templates:
        content = root / "content"
        (content / "index.template.html").write_text(
            "<!DOCTYPE html><html><body><h1>Home</h1>{{recent 3}}</body></html>\n")
        (content / "about.template.html").write_text(
            "<!DOCTYPE html><html><body><h1>About</h1>{{site_url}}</body></html>\n")


def build(binary: Path, root: Path, site: str = SITE) -> Path:
    env = os.environ | {
        "BLOG_ROOT": str(root),
        "BLOG_SITE_URL": site,
        "BLOG_TODAY": "2026-12-01",
    }
    subprocess.run([str(binary)], env=env, check=True, capture_output=True, timeout=60)
    return root / "public"


def sitemap_locs(public: Path, label: str) -> list[str]:
    try:
        tree = ET.parse(public / "sitemap.xml")
    except ET.ParseError as err:
        # An unescaped & or < in a loc produces exactly this.
        raise AssertionError(f"{label}: sitemap.xml is not well-formed XML: {err}") from err
    return [url.find("sm:loc", NS).text for url in tree.getroot().findall("sm:url", NS)]


def emitted_pages(public: Path) -> set[str]:
    """Site-relative URLs for every HTML page under public/, excluding preview."""
    pages = set()
    for path in public.rglob("*.html"):
        rel = path.relative_to(public).as_posix()
        if rel.startswith("preview/"):
            continue
        if rel == "index.html":
            pages.add("/")
        elif rel.endswith("/index.html"):
            pages.add("/" + rel[: -len("index.html")])
        else:
            pages.add("/" + rel)
    return pages


def check(public: Path, label: str, site: str = SITE) -> set[str]:
    locs = sitemap_locs(public, label)
    assert len(locs) == len(set(locs)), f"{label}: duplicate <loc> entries"
    for loc in locs:
        assert loc.startswith(site + "/"), f"{label}: {loc} is not under {site}"
    listed = {loc[len(site):] for loc in locs}
    emitted = emitted_pages(public)
    phantom = sorted(listed - emitted)
    missing = sorted(emitted - listed)
    assert not phantom, f"{label}: sitemap lists pages the build never wrote: {phantom}"
    assert not missing, f"{label}: sitemap omits pages the build wrote: {missing}"
    return listed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, default=Path("zig-out/bin/blog-build"))
    args = parser.parse_args()
    binary = args.bin.resolve()

    with tempfile.TemporaryDirectory(prefix="blog-sitemap-") as temp:
        bare_root = Path(temp) / "bare"
        write_site(bare_root, templates=False)
        bare = check(build(binary, bare_root), "fresh site")
        # The reported defect: a site with no optional templates has no
        # homepage and no about page, so neither belongs in the sitemap.
        assert not (bare_root / "public/index.html").exists()
        assert not (bare_root / "public/about.html").exists()
        assert "/" not in bare, "fresh site: sitemap advertises a homepage that was not built"
        assert "/about.html" not in bare, "fresh site: sitemap advertises /about.html that was not built"
        # ... while the pages the build does write are all there.
        for page in ["/essays.html", "/arc/doctrine.html", "/canon/", "/lab/", "/objects/",
                     "/workshop/", "/substrate/", "/posts/hello.html",
                     "/canon/lineage/44.html"]:
            assert page in bare, f"fresh site: sitemap omits {page}"
        # Drafts and future-dated posts stay out of the sitemap.
        assert not any("draft-note" in p or "future-note" in p for p in bare)
        # Post entries carry the post date as lastmod.
        tree = ET.parse(bare_root / "public/sitemap.xml")
        lastmod = {
            url.find("sm:loc", NS).text: (url.find("sm:lastmod", NS).text if url.find("sm:lastmod", NS) is not None else None)
            for url in tree.getroot().findall("sm:url", NS)
        }
        assert lastmod[SITE + "/posts/hello.html"] == "2026-11-01"

        tpl_root = Path(temp) / "templated"
        write_site(tpl_root, templates=True)
        templated = check(build(binary, tpl_root), "templated site")
        assert "/" in templated, "templated site: homepage missing from sitemap"
        assert "/about.html" in templated, "templated site: about page missing from sitemap"

        # A committed public/index.html with no template is still served, so it
        # stays in the sitemap even though this build did not write it.
        kept_root = Path(temp) / "committed"
        write_site(kept_root, templates=False)
        (kept_root / "public").mkdir(parents=True)
        (kept_root / "public/index.html").write_text("<!DOCTYPE html><title>Home</title>\n")
        kept = check(build(binary, kept_root), "site with a committed homepage")
        assert "/" in kept, "committed homepage: sitemap omits a page that is served"
        assert "/about.html" not in kept, "committed homepage: sitemap invents /about.html"

        # A post slug that carries an XML metacharacter, on a site served from
        # a path prefix. Before the fix, `<loc>` held a bare `&` and the whole
        # sitemap failed to parse. (The site URL case is covered by the unit
        # test "sitemap escapes XML metacharacters in loc and lastmod".)
        amp_root = Path(temp) / "ampersand"
        write_site(amp_root, templates=False)
        (amp_root / "content/posts" / (AMP_POST + ".md")).write_text(
            f"---\ntitle: P&L basics\ndate: 2026-11-03\nsummary: Ampersand fixture\n"
            f"---\n\nBody for {AMP_POST}.\n")
        amp_public = build(binary, amp_root, site=PREFIX_SITE)
        amp = check(amp_public, "post slug with an ampersand", site=PREFIX_SITE)
        assert "/posts/" + AMP_POST + ".html" in amp, "ampersand site: escaped post page missing"
        amp_xml = (amp_public / "sitemap.xml").read_text()
        assert "&amp;" in amp_xml, "ampersand site: ampersand was not escaped"
        assert f"<loc>{PREFIX_SITE}/posts/{AMP_POST}.html</loc>" not in amp_xml, \
            "ampersand site: bare ampersand left in a <loc>"

    print("SITEMAP_TASK_OK fresh=no-phantom-root-or-about templates=home-and-about-listed "
          "committed=homepage-kept ampersand-slug=escaped sections=listed canon=listed "
          "drafts=excluded lastmod=post-date locs=emit-parity xml=parsed")


if __name__ == "__main__":
    main()
