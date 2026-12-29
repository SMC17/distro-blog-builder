# distro-blog-builder status

| | |
|---|---|
| Proof level | **unit-tested** (see [proof levels](https://github.com/SMC17/SMC17/blob/main/STANDARDS.md#proof-levels)) |
| Last verified | 2026-12-29, fresh clone, Linux x86_64, Zig 0.16.0 |
| Command | `zig build test --summary all` |
| Result | 57/57 tests passed |

Output contracts: `python3 tools/check_calendar.py` and
`python3 tools/check_sitemap.py`.

What comes next: [ROADMAP.md](ROADMAP.md) and the [open issues](https://github.com/SMC17/distro-blog-builder/issues).
