// PassKeen (passkeen.com): permit practice app. Paid questions live in D1 (pk_bank), never in this repo.
const J=(o,s=200)=>new Response(JSON.stringify(o),{status:s,headers:{'content-type':'application/json','cache-control':'no-store'}});
const AB='ABCDEFGHJKLMNPQRSTUVWXYZ23456789',rnd=n=>Array.from(crypto.getRandomValues(new Uint8Array(n)),x=>AB[x%32]).join('');
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
async function hmac(key,msg){const k=await crypto.subtle.importKey('raw',new TextEncoder().encode(key),{name:'HMAC',hash:'SHA-256'},false,['sign']);return hex(await crypto.subtle.sign('HMAC',k,new TextEncoder().encode(msg)))}
function same(a,b){if(a.length!==b.length)return false;let d=0;for(let i=0;i<a.length;i++)d|=a.charCodeAt(i)^b.charCodeAt(i);return d===0}
const EVENTS=['check_start','check_done','pay_click'];
export async function passkeen(q,env){const u=new URL(q.url),p=u.pathname,db=env.DB;
 if((q.headers.get('x-pk-host')||u.hostname)==='www.passkeen.com')return Response.redirect('https://passkeen.com'+p+u.search,301);
 try{
 if(p==='/api/hit'&&q.method==='POST'){const n=(await q.text()).slice(0,20);if(EVENTS.includes(n))await db.prepare("INSERT INTO pk_hits(day,name,n) VALUES(date('now'),?,1) ON CONFLICT(day,name) DO UPDATE SET n=n+1").bind(n).run();return new Response(null,{status:204})}
 if(p==='/api/checkout'&&q.method==='POST'){
  if(!env.PADDLE_CLIENT_TOKEN||!env.PADDLE_PRICE||!env.PADDLE_WEBHOOK_SECRET)return J({error:'Sales open soon. The free check works now.'},503);
  const id=rnd(26);await db.prepare("INSERT INTO pk_orders(id,status,created) VALUES(?,'new',datetime('now'))").bind(id).run();
  return J({order:id,token:env.PADDLE_CLIENT_TOKEN,price:env.PADDLE_PRICE,env:env.PADDLE_ENV==='production'?'production':'sandbox'})}
 if(p==='/api/paddle'&&q.method==='POST'){
  const raw=await q.text(),h=Object.fromEntries((q.headers.get('paddle-signature')||'').split(';').map(x=>x.split('=')));
  const fail=r=>{console.log('webhook rejected:',r);return new Response('rejected',{status:400})};
  if(!env.PADDLE_WEBHOOK_SECRET||!h.ts||!h.h1)return fail('no signature');
  if(Math.abs(Date.now()/1000-+h.ts)>300)return fail('old');
  if(!same(await hmac(env.PADDLE_WEBHOOK_SECRET,h.ts+':'+raw),h.h1))return fail('signature');
  const ev=JSON.parse(raw),d=ev.data||{};
  if(ev.event_type==='transaction.completed'){
   const o=await db.prepare('SELECT * FROM pk_orders WHERE id=?').bind((d.custom_data||{}).order||'').first();if(!o)return fail('unknown order');
   if(!(d.items||[]).some(i=>(i.price||{}).id===env.PADDLE_PRICE))return fail('price');
   if(o.status==='new')await db.prepare("UPDATE pk_orders SET status='paid',txn=?,code=?,paid_at=datetime('now') WHERE id=? AND status='new'").bind(d.id||'','PR-'+rnd(5)+'-'+rnd(5),o.id).run()}
  else if(ev.event_type&&ev.event_type.startsWith('adjustment.')&&d.action==='refund'&&d.status==='approved'&&d.transaction_id)
   await db.prepare("UPDATE pk_orders SET status='refunded' WHERE txn=?").bind(d.transaction_id).run();
  return new Response('ok')}
 if(p.startsWith('/api/order/')){const o=await db.prepare("SELECT * FROM pk_orders WHERE id=? AND status='paid'").bind(p.slice(11)).first();if(!o)return J({pending:true});
  const c=await db.prepare('UPDATE pk_orders SET seen=1 WHERE id=? AND seen=0').bind(o.id).run();return J({code:o.code,ref:o.txn,first:c.meta.changes===1,gads:env.GADS_SEND_TO||''})}
 if(p==='/api/bank'&&q.method==='POST'){const b=await q.json().catch(()=>({}));const raw=String(b.code||'').toUpperCase().replace(/[^A-Z0-9]/g,'').replace(/^PR/,''),dev=String(b.dev||'').slice(0,40);
  const code='PR-'+raw.slice(0,5)+'-'+raw.slice(5,10),o=raw.length===10&&await db.prepare("SELECT id FROM pk_orders WHERE code=? AND status='paid'").bind(code).first();
  if(!o)return J({error:"That code doesn't work. Check each letter, or email hello.swellcraft@gmail.com."},403);if(!dev)return J({error:'Reload the page and try again.'},400);
  await db.prepare('INSERT OR IGNORE INTO pk_devices(code,dev) SELECT ?1,?2 WHERE (SELECT count(*) FROM pk_devices WHERE code=?1)<5').bind(code,dev).run();
  if(!await db.prepare('SELECT 1 x FROM pk_devices WHERE code=? AND dev=?').bind(code,dev).first())return J({error:'This code is already used on five devices. Email hello.swellcraft@gmail.com for help.'},403);
  const bk=await db.prepare('SELECT json FROM pk_bank WHERE id=1').first();if(!bk)return J({error:'Something went wrong. Please try again.'},500);
  return new Response('{"code":'+JSON.stringify(code)+',"bank":'+bk.json+'}',{headers:{'content-type':'application/json','cache-control':'no-store'}})}
 if(p.startsWith('/api/'))return J({error:'Not found'},404);
 }catch(e){console.log('pk error',p,e.message);return J({error:'Something went wrong. Please try again.'},500)}
 if(p.startsWith('/pk/'))return new Response('Not found',{status:404});
 const r=await env.ASSETS.fetch(new Request(new URL('/pk'+p+u.search,u.origin),q));
 if(env.GADS_ID&&r.ok&&(r.headers.get('content-type')||'').includes('html')){const g=`<script async src="https://www.googletagmanager.com/gtag/js?id=${env.GADS_ID}"></script><script>window.dataLayer=[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','${env.GADS_ID}')</script>`;return new HTMLRewriter().on('head',{element(e){e.append(g,{html:true})}}).transform(r)}
 return r}
// Owner upload of the full question bank: POST /api/pk-bank with header x-key matching pk_admin.key (set in D1, never in this repo).
export async function passkeenBank(q,env){
 if(q.method!=='POST')return J({error:'method'},405);
 const row=await env.DB.prepare('SELECT key FROM pk_admin WHERE id=1').first(),k=q.headers.get('x-key')||'';
 if(!row||row.key.length<32||!same(row.key,k))return J({error:'no'},403);
 const t=await q.text();let b;try{b=JSON.parse(t)}catch(e){return J({error:'bad json'},400)}
 if(!Array.isArray(b.SIGNS)||!Array.isArray(b.CORE)||!b.ST||!['CA','TX','FL','NY'].every(s=>b.ST[s]&&Array.isArray(b.ST[s].q)))return J({error:'bad shape'},400);
 await env.DB.prepare("INSERT OR REPLACE INTO pk_bank(id,json,updated) VALUES(1,?,datetime('now'))").bind(t).run();
 return J({ok:true,states:Object.fromEntries(Object.entries(b.ST).map(([s,x])=>[s,x.q.length])),core:b.CORE.length,signs:b.SIGNS.length})}
