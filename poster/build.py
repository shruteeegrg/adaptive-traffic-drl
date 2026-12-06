"""Builds poster/poster.html, the PDF (A1, 594 x 841 mm) and a preview PNG.   python poster/build.py"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import charts

html = (HERE / "template.html").read_text()
bars, _ = charts.result_bars()
for key, val in {"<!--PIPELINE-->": charts.pipeline(), "<!--NETWORK-->": charts.network(), "<!--BARS-->": bars, "<!--HEAT-->": charts.heatmap()}.items():
    assert key in html, key
    html = html.replace(key, val)
(HERE / "poster.html").write_text(html)

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 2245, "height": 3179})
    pg.goto((HERE / "poster.html").as_uri()); pg.wait_for_timeout(800)
    print("overflow (px beyond page):", pg.evaluate("document.querySelector('.page').scrollHeight - document.querySelector('.page').clientHeight"),
          pg.evaluate("[...document.querySelectorAll('.page > *')].map(e => [e.className, Math.round(e.getBoundingClientRect().height / 3.7795)])"))
    pg.screenshot(path=str(HERE / "preview.png"), full_page=False)
    pg.pdf(path=str(HERE / "poster_A1.pdf"), width="594mm", height="841mm", print_background=True, prefer_css_page_size=True)
    b.close()
