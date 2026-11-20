# Variant of figures/render.py: page size read from the SVG viewBox (the figures are 1600 wide).
# Usage: python render.py <in.svg> <out.png> <out.pdf> <scale>
import sys, asyncio, pathlib, re
from playwright.async_api import async_playwright
async def main(svg, png, pdf, scale):
    src = pathlib.Path(svg).read_text()
    vb = re.search(r'viewBox="0 0 (\d+(?:\.\d+)?) (\d+(?:\.\d+)?)"', src)
    w, h = int(float(vb.group(1))), int(float(vb.group(2)))
    html = pathlib.Path(png).with_suffix(".html")
    html.write_text(f"<!doctype html><html><body style='margin:0;background:#fff'>{src}</body></html>")
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
        await pg.goto(f"file://{html}")
        await pg.screenshot(path=png, clip={"x": 0, "y": 0, "width": w, "height": h})
        await pg.pdf(path=pdf, width=f"{w}px", height=f"{h}px", print_background=True, page_ranges="1")
        await b.close()
    html.unlink()
asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])))
