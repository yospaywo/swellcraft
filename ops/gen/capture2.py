# Recapture first screen + full page; paste the existing clean map image back in
import asyncio, sys
from playwright.async_api import async_playwright
from PIL import Image
import numpy as np
S=sys.argv[1:]
def grey(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(int)
    return float((np.abs(a-[229,228,224]).sum(2)<8).mean())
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
          box=await pg.evaluate("(()=>{const r=document.querySelector('iframe.map').getBoundingClientRect();return [r.left,r.top+scrollY]})()")
          await pg.add_style_tag(content='.mbar,.fab{display:none!important}body{padding-bottom:0!important}')
          await pg.evaluate('scrollTo(0,0)'); await pg.wait_for_timeout(300)
          await pg.screenshot(path=f'vid/{s}-full.png',full_page=True)
          f=Image.open(f'vid/{s}-full.png'); f.paste(Image.open(f'vid/{s}-map.png'),(int(box[0]*2),int(box[1]*2))); f.save(f'vid/{s}-full.png')
          print(s,'full',f.size,'map grey share',round(grey(f'vid/{s}-map.png'),3))
      await ctx.close()
    await br.close()
asyncio.run(main())
