"""Render every section.fig in relatives/diagrams/comics.html to relatives/images/<id>.png."""
from pathlib import Path
from playwright.sync_api import sync_playwright
here = Path(__file__).resolve().parent
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    pg = b.new_page(viewport={"width": 1500, "height": 900}, device_scale_factor=1.5)
    pg.goto((here / "diagrams" / "comics.html").as_uri()); pg.wait_for_timeout(600)
    for i in pg.eval_on_selector_all("section.fig", "els => els.map(e => e.id)"):
        pg.locator(f"#{i}").screenshot(path=str(here / "images" / f"{i}.png")); print("rendered", i)
    b.close()
