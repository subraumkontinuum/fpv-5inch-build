"""MkDocs hooks: build the home page from README.md and point links outside docs/ to GitHub."""
import re
from pathlib import Path

REPO = "https://github.com/subraumkontinuum/fpv-5inch-build/blob/main/"
ROOT = Path(__file__).resolve().parent.parent


def on_pre_build(config):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme = readme.replace("](docs/", "](")          # docs/x.md -> x.md
    readme = re.sub(r"\]\((?!https?://|#|[0-9]{2}-|images/)([^)]+)\)", lambda m: f"]({REPO}{m.group(1)})", readme)
    (ROOT / "docs" / "index.md").write_text(readme, encoding="utf-8")
    build_all_in_one(config)


def build_all_in_one(config):
    """All numbered docs in nav order on one page (website only, generated)."""
    order = []
    def walk(items):
        for it in items:
            for v in (it.values() if isinstance(it, dict) else [it]):
                if isinstance(v, list):
                    walk(v)
                elif isinstance(v, str) and re.match(r"\d\d-.*\.md$", v):
                    order.append(v)
    walk(config["nav"])
    parts = ["# All in one page\n\nEvery doc from A to Z on one page, in menu order, for reading straight through or printing.\n"]
    for f in order:
        md = (ROOT / "docs" / f).read_text(encoding="utf-8")
        md = re.sub(r"\n---\n\n<sub>.*?</sub>\s*$", "\n", md, flags=re.S)
        md = re.sub(r"^(#{1,5}) ", lambda m: "#" + m.group(1) + " ", md, flags=re.M)  # H1 -> H2 ...
        parts.append(md.strip() + "\n")
    (ROOT / "docs" / "all-in-one.md").write_text("\n---\n\n".join(parts), encoding="utf-8")


def on_page_markdown(markdown, page, config, files):
    # prev/next footer is for GitHub readers; the site has its own
    markdown = re.sub(r"\n---\n\n<sub>.*?</sub>\s*$", "\n", markdown, flags=re.S)
    # ../config/x, ../tools/x, ../hardware/x, ../LICENSE -> GitHub
    return re.sub(r"\]\(\.\./([^)]+)\)", lambda m: f"]({REPO}{m.group(1)})", markdown)
