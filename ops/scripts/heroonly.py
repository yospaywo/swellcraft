import asyncio,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch(); ctx=await br.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True); pg=await ctx.new_page()
    for s in sys.argv[1:]:
      await pg.goto(f'http://localhost:8765/{s}/',wait_until='networkidle'); await pg.wait_for_timeout(800)
      await pg.screenshot(path=f'vid/{s}-hero-x3.png')
    await br.close()
asyncio.run(main())
