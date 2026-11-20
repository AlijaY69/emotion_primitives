import sys, asyncio, pathlib
from playwright.async_api import async_playwright
async def main(svg, png, pdf, scale):
    html = pathlib.Path(png).with_suffix(".html")
    html.write_text(f"<!doctype html><html><body style='margin:0;background:#fff'>{pathlib.Path(svg).read_text()}</body></html>")
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1600, "height": 1010}, device_scale_factor=scale)
        await pg.goto(f"file://{html}")
        await pg.screenshot(path=png, clip={"x": 0, "y": 0, "width": 1600, "height": 1010})
        await pg.pdf(path=pdf, width="1600px", height="1010px", print_background=True, page_ranges="1")
        await b.close()
    html.unlink()
asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])))
