"""MkDocs hooks: build the home page from README.md and point links outside docs/ to GitHub."""
import re
from pathlib import Path

REPO = "https://github.com/subraumkontinuum/fpv-5inch-build/blob/main/"
ROOT = Path(__file__).resolve().parent.parent


def on_pre_build(config):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme = readme.replace("](docs/", "](").replace('src="docs/', 'src="')          # docs/x.md -> x.md
    readme = re.sub(r"\]\((?!https?://|#|[0-9]{2}-|images/|all-in-one)([^)]+)\)", lambda m: f"]({REPO}{m.group(1)})", readme)
    (ROOT / "docs" / "index.md").write_text(readme, encoding="utf-8")
    # ground station page as a demo on the website (simulates a quad when not served by live_telemetry.py)
    (ROOT / "docs" / "demo").mkdir(exist_ok=True)
    (ROOT / "docs" / "demo" / "ground-station.html").write_text(
        (ROOT / "tools" / "live_telemetry.html").read_text(encoding="utf-8"), encoding="utf-8")
    for name in ("manifest.webmanifest", "sw.js", "gs-icon-192.png", "gs-icon-512.png"):   # installable app
        (ROOT / "docs" / "demo" / name).write_bytes((ROOT / "tools" / name).read_bytes())
    for net in (ROOT / "ai" / "models").glob("*.onnx"):     # trained gate networks (Angle, Acro), loaded by the page's "trained network"
        (ROOT / "docs" / "demo" / net.name).write_bytes(net.read_bytes())
    # the Video tab: the example flight with what was counted in it; the detection model (11 MB) is fetched by the workflow and is not in the repo
    for f in [*sorted((ROOT / "tools" / "media").iterdir()), *sorted((ROOT / "tools" / "models").glob("yolo11n.onnx"))]:
        (ROOT / "docs" / "demo" / f.name).write_bytes(f.read_bytes())
    (ROOT / "docs" / "demo" / "flights").mkdir(exist_ok=True)              # the Blackbox tab: all flights as reports, without positions
    for f in (ROOT / "data" / "flights").glob("*.json"):
        if f.name != "names.json":
            (ROOT / "docs" / "demo" / "flights" / f.name).write_bytes(f.read_bytes())
    # the Update tab installs from here: radio files and quad settings with versions; the voice files are made now (espeak-ng) and are not in the repo
    import sys
    sys.path.insert(0, str(ROOT / "site-tools"))
    import update_package
    update_package.build(ROOT / "docs" / "demo" / "update")
    build_all_in_one(config)


def build_all_in_one(config):
    import sys
    sys.path.insert(0, str(ROOT / "site-tools"))
    import all_in_one
    all_in_one.build()


def on_page_markdown(markdown, page, config, files):
    if page.file.src_uri == 'all-in-one.md':                  # no site menu beside it: its own contents are the menu. The search already has the single pages
        page.meta.update(hide=['navigation'], search={'exclude': True})
    # prev/next footer is for GitHub readers; the site has its own
    markdown = re.sub(r"\n---\n\n<sub>.*?</sub>\s*$", "\n", markdown, flags=re.S)
    if page.url:                                               # pictures written as HTML: MkDocs leaves their addresses alone, but every page is a folder of its own
        markdown = markdown.replace('src="images/', 'src="../images/')
    # ../config/x, ../tools/x, ../hardware/x, ../LICENSE -> GitHub
    return re.sub(r"\]\(\.\./([^)]+)\)", lambda m: f"]({REPO}{m.group(1)})", markdown)


def on_page_content(html, page, config, files):
    return re.sub(r'<img (?![^>]*loading=)', '<img loading="lazy" ', html)


def on_post_build(config):
    # 35-plan was merged into 26-roadmap: keep the old address alive
    old = Path(config["site_dir"]) / "35-plan"
    old.mkdir(exist_ok=True)
    (old / "index.html").write_text('<!DOCTYPE html><meta charset="utf-8"><title>Moved</title>'
                                    '<meta http-equiv="refresh" content="0; url=../26-roadmap/"><a href="../26-roadmap/">Plan and open items</a>', encoding="utf-8")
