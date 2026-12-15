import asyncio,json,sys
from playwright.async_api import async_playwright
S=sys.argv[1:]
async def main():
  O=json.load(open('/tmp/offsets.json'))
  async with async_playwright() as p:
    br=await p.chromium.launch(); ctx=await br.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True); pg=await ctx.new_page()
    for s in S:
      await pg.goto(f'http://localhost:8765/{s}/',wait_until='networkidle')
      await pg.add_style_tag(content='.mbar,.fab{display:none!important}body{padding-bottom:0!important}')
      r=await pg.evaluate("""(()=>{const t=e=>e?Math.round(e.getBoundingClientRect().top+scrollY):0;
        const sec=[...document.querySelectorAll('section')];
        const svc=sec.find(x=>x.querySelector('.card.ph'));const rev=sec.find(x=>x.querySelector('blockquote'));const find=sec.find(x=>x.querySelector('iframe.map'));
        return {work:t(document.getElementById('work')),svc:t(svc),rev:t(rev),find:t(find)}})()""")
      O[s]={k:max(0,v*2-60) for k,v in r.items()}; print(s,O[s])
    await br.close()
  json.dump(O,open('/tmp/offsets.json','w'))
asyncio.run(main())
