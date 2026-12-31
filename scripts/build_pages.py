#!/usr/bin/env python3
"""Build iframe-ready tool pages from the finished source HTML files."""

from pathlib import Path
import re
import shutil

ROOT = Path("/workspace")
UPLOADS = Path("/home/ubuntu/.cursor/projects/workspace/uploads")

TOOLS = [
    {
        "src": "tool_13c0.html",
        "slug": "new-homeowner-checklist",
        "title": "Utah New Homeowner Checklist",
    },
    {
        "src": "tool_3ece.html",
        "slug": "buyer-due-diligence",
        "title": "Utah Due Diligence Checklist",
    },
    {
        "src": "tool_8e77.html",
        "slug": "first-time-buyer-assistance",
        "title": "Utah First-Time Buyer Checklist",
    },
    {
        "src": "tool_60ea.html",
        "slug": "seller-net-sheet",
        "title": "Utah Seller Net Sheet Worksheet",
    },
    {
        "src": "tool_c5f1.html",
        "slug": "closing-costs",
        "title": "Utah Closing Costs Explainer",
    },
    {
        "src": "tool_6b4f.html",
        "slug": "regions-comparison",
        "title": "Utah Regions Comparison",
    },
    {
        "src": "tool_37d5.html",
        "slug": "new-construction-toolkit",
        "title": "Utah New Construction Buyer Checklist",
    },
    {
        "src": "tool_1c1b.html",
        "slug": "area-quiz",
        "title": "Which Utah Area Fits Your Priorities",
    },
    {
        "src": "tool_daa9.html",
        "slug": "repc-deadline-planner",
        "title": "Utah REPC Deadline Planner",
    },
]

IFRAME_CSS = """
html, body { max-width: 100%; overflow-x: hidden; background: #FFFFFF; }
body { min-width: 0; }
.bh-wrap { width: 100%; max-width: 100%; }
img, svg, video, canvas { max-width: 100%; height: auto; }
input, select, textarea, button { max-width: 100%; }
input[type=text], input[type=number], input[type=date], select { min-width: 0; }
.bh-btn, button.bh-btn { max-width: 100%; white-space: normal; text-align: center; }
table { width: 100%; max-width: 100%; table-layout: fixed; }
th, td { overflow-wrap: break-word; word-break: normal; hyphens: manual; }
.bh-check li, .bh-q label, p, li, a { overflow-wrap: break-word; word-break: normal; }
@media (max-width: 719px) {
  h1 { font-size: 1.7rem; }
  h2 { font-size: 1.35rem; }
  .bh-wrap { padding: 16px 12px 24px; }
  table { font-size: 0.82rem; }
  th, td { padding: 6px 5px; }
}
"""

HEIGHT_SCRIPT = """<script>
(function(){
  function docHeight(){
    var doc = document.documentElement;
    var body = document.body;
    return Math.ceil(Math.max(
      doc ? doc.scrollHeight : 0,
      doc ? doc.offsetHeight : 0,
      body ? body.scrollHeight : 0,
      body ? body.offsetHeight : 0
    ));
  }
  function send(){
    if (!window.parent || window.parent === window) return;
    window.parent.postMessage({type:'brookhill-tool-height', height: docHeight()}, '*');
  }
  window.addEventListener('load', send);
  window.addEventListener('resize', send);
  document.addEventListener('click', function(){ setTimeout(send, 0); setTimeout(send, 80); });
  document.addEventListener('change', function(){ setTimeout(send, 0); setTimeout(send, 80); });
  document.addEventListener('input', function(){ setTimeout(send, 0); });
  document.addEventListener('reset', function(){ setTimeout(send, 0); setTimeout(send, 80); });
  if (window.ResizeObserver) {
    var ro = new ResizeObserver(send);
    if (document.documentElement) ro.observe(document.documentElement);
    if (document.body) ro.observe(document.body);
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(send);
  setTimeout(send, 40);
  setTimeout(send, 250);
  setTimeout(send, 800);
})();
</script>
"""


def visible_text(html: str) -> str:
    html = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
    html = re.sub(r"<style[\s\S]*?</style>", " ", html, flags=re.I)
    html = re.sub(r"<[^>]+>", " ", html)
    html = re.sub(r"&nbsp;", " ", html)
    html = re.sub(r"\s+", " ", html)
    return html.strip()


def transform(html: str) -> str:
    if "</style>" not in html:
        raise SystemExit("missing style block")
    html = html.replace("</style>", IFRAME_CSS + "\n</style>", 1)
    html = html.replace(
        'a.target = "_blank"; a.rel = "noopener";',
        'a.target = "_top";',
    )
    html = re.sub(
        r'(<a\b[^>]*href="https://brookhillrealestate\.kw\.com[^"]*"[^>]*)>',
        lambda m: re.sub(r'\s+target="[^"]*"', "", m.group(1)).replace(
            "<a", '<a target="_top"', 1
        )
        + ">",
        html,
    )
    if "</body>" not in html:
        raise SystemExit("missing body close")
    html = html.replace("</body>", HEIGHT_SCRIPT + "\n</body>", 1)
    return html


def main() -> None:
    sources_dir = ROOT / "sources"
    sources_dir.mkdir(exist_ok=True)
    for tool in TOOLS:
        src = UPLOADS / tool["src"]
        original = src.read_text(encoding="utf-8")
        title_match = re.search(r"<title>(.*?)</title>", original)
        if not title_match or tool["title"] not in title_match.group(1):
            raise SystemExit(f"title mismatch for {tool['src']}: {title_match}")
        shutil.copy2(src, sources_dir / f"{tool['slug']}.html")
        built = transform(original)
        dest_dir = ROOT / tool["slug"]
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / "index.html"
        dest.write_text(built, encoding="utf-8")
        src_text = visible_text(original)
        out_text = visible_text(built)
        if src_text != out_text:
            raise SystemExit(f"text changed for {tool['slug']}")
        if "brookhill-tool-height" not in built:
            raise SystemExit(f"missing height script for {tool['slug']}")
        print(f"wrote {dest.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
