# Phone captures for pictures and videos: first screen (x2 and x3), action bar, full page with the live map pasted in
import asyncio
from playwright.async_api import async_playwright
from PIL import Image
import sys
S=sys.argv[1:] or ['eleanors-cut-inn','go-glam-hair','buys-plumbers','euroworx','images-1']
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch()
    for sc,tag in [(2,''),(3,'-x3')]:
      ctx=await br.new_context(viewport={'width':390,'height':844},device_scale_factor=sc,is_mobile=True,has_touch=True)
      pg=await ctx.new_page()
      for s in S:
        await pg.goto(f'http://localhost:8765/{s}/',wait_until='networkidle'); await pg.wait_for_timeout(800)
        await pg.screenshot(path=f'vid/{s}-hero{tag}.png')
        if sc==2:
          await pg.locator('.mbar').screenshot(path=f'vid/{s}-bar.png')
          m=pg.locator('iframe.map'); await m.scroll_into_view_if_needed(); await pg.wait_for_timeout(2500)
          await m.screenshot(path=f'vid/{s}-map.png')
          box=await pg.evaluate("(()=>{const r=document.querySelector('iframe.map').getBoundingClientRect();return [r.left,r.top+scrollY]})()")
          await pg.add_style_tag(content='.mbar,.fab{display:none!important}body{padding-bottom:0!important}')
          await pg.evaluate('scrollTo(0,0)'); await pg.wait_for_timeout(300)
          await pg.screenshot(path=f'vid/{s}-full.png',full_page=True)
          f=Image.open(f'vid/{s}-full.png'); f.paste(Image.open(f'vid/{s}-map.png'),(int(box[0]*2),int(box[1]*2))); f.save(f'vid/{s}-full.png')
      await ctx.close()
    await br.close()
asyncio.run(main())
