"""Render every <section class="fig" id=...> in diagrams/figures.html to docs/images/<id>.png."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
src = root / "diagrams" / "figures.html"
out = root / "docs" / "images"
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    pg = b.new_page(viewport={"width": 1500, "height": 1000}, device_scale_factor=1.5)
    pg.goto(src.as_uri())
    pg.wait_for_timeout(600)
    ids = pg.eval_on_selector_all("section.fig", "els => els.map(e => e.id)")
    for i in ids:
        pg.locator(f"#{i}").screenshot(path=str(out / f"{i}.png"))
        print("rendered", i)
    b.close()
