"""Render every section.fig in journey/diagrams/figures.html to journey/images/<id>.png."""
from pathlib import Path
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
src, out = here / "diagrams" / "figures.html", here / "images"
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    pg = b.new_page(viewport={"width": 1500, "height": 1000}, device_scale_factor=1.5)
    pg.goto(src.as_uri()); pg.wait_for_timeout(600)
    for i in pg.eval_on_selector_all("section.fig", "els => els.map(e => e.id)"):
        pg.locator(f"#{i}").screenshot(path=str(out / f"{i}.png")); print("rendered", i)
    b.close()
