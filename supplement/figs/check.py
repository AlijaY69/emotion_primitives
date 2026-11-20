# Layout check: text wider than its declared container (data-maxw), text-text overlaps, text outside canvas.
import sys, asyncio, pathlib
from playwright.async_api import async_playwright
JS = """
() => {
  const svg = document.querySelector('svg'); const H = svg.viewBox.baseVal.height, W = svg.viewBox.baseVal.width;
  const out = []; const boxes = [];
  for (const t of svg.querySelectorAll('text')) {
    const b = t.getBBox(); const s = t.textContent.slice(0, 50);
    const mw = t.getAttribute('data-maxw');
    if (mw && b.width > +mw) out.push(`WIDE ${b.width.toFixed(0)}>${mw}: ${s}`);
    if (b.x < 0 || b.y < 0 || b.x + b.width > W || b.y + b.height > H) out.push(`OUTSIDE: ${s}`);
    boxes.push([b, s]);
  }
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const [a, sa] = boxes[i], [c, sc] = boxes[j];
    const ox = Math.min(a.x + a.width, c.x + c.width) - Math.max(a.x, c.x);
    const oy = Math.min(a.y + a.height, c.y + c.height) - Math.max(a.y, c.y);
    if (ox > 1 && oy > 3) out.push(`OVERLAP: "${sa}" / "${sc}"`);
  }
  return out;
}
"""
async def main(paths):
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1600, "height": 1200})
        for svg in paths:
            await pg.set_content(f"<!doctype html><html><body style='margin:0'>{pathlib.Path(svg).read_text()}</body></html>")
            await pg.wait_for_timeout(300)
            res = await pg.evaluate(JS)
            print(svg, "OK" if not res else ""); [print("  ", r) for r in res]
        await b.close()
asyncio.run(main(sys.argv[1:]))
