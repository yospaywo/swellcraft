// PassKeen (passkeen.com): permit practice app + Wonderlic prep (/wonderlic/, prod 'wl'). Paid questions live in D1 (pk_bank), never in this repo.
const J=(o,s=200)=>new Response(JSON.stringify(o),{status:s,headers:{'content-type':'application/json','cache-control':'no-store'}});
const AB='ABCDEFGHJKLMNPQRSTUVWXYZ23456789',rnd=n=>Array.from(crypto.getRandomValues(new Uint8Array(n)),x=>AB[x%32]).join('');
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
async function hmac(key,msg){const k=await crypto.subtle.importKey('raw',new TextEncoder().encode(key),{name:'HMAC',hash:'SHA-256'},false,['sign']);return hex(await crypto.subtle.sign('HMAC',k,new TextEncoder().encode(msg)))}
function same(a,b){if(a.length!==b.length)return false;let d=0;for(let i=0;i<a.length;i++)d|=a.charCodeAt(i)^b.charCodeAt(i);return d===0}
async function dev(db,b){const raw=String(b.code||'').toUpperCase().replace(/[^A-Z0-9]/g,'').replace(/^PR/,''),code='PR-'+raw.slice(0,5)+'-'+raw.slice(5,10);if(raw.length!==10||!b.dev)return null;const ok=await db.prepare("SELECT 1 x FROM pk_devices d JOIN pk_orders o ON o.code=d.code WHERE d.code=? AND d.dev=? AND o.status='paid'").bind(code,String(b.dev).slice(0,40)).first();return ok?code:null}
const EVENTS=['check_start','check_done','pay_click','wl_start','wl_done','wl_pay'];
export async function passkeen(q,env0){const u=new URL(q.url),p=u.pathname,db=env0.DB;let env=env0;
 if(p.startsWith('/api/')){try{const r=await db.prepare('SELECT k,v FROM pk_config').all();env={...Object.fromEntries((r.results||[]).map(x=>[x.k,x.v])),...Object.fromEntries(Object.entries(env0).filter(([k,v])=>typeof v==='string'&&v))};env.DB=db}catch(e){}}
 if((q.headers.get('x-pk-host')||u.hostname)==='www.passkeen.com')return Response.redirect('https://passkeen.com'+p+u.search,301);
 try{
 if(p==='/api/hit'&&q.method==='POST'){const n=(await q.text()).slice(0,20);if(EVENTS.includes(n))await db.prepare("INSERT INTO pk_hits(day,name,n) VALUES(date('now'),?,1) ON CONFLICT(day,name) DO UPDATE SET n=n+1").bind(n).run();return new Response(null,{status:204})}
 if(p==='/api/checkout'&&q.method==='POST'){
  const bd=await q.json().catch(()=>({})),wl=bd.prod==='wl',link=wl?env.WL_LINK:env.POLAR_LINK,prod=wl?env.WL_PRODUCT:env.POLAR_PRODUCT;
  if(!link||!prod||!env.POLAR_WEBHOOK_SECRET)return J({error:'Sales open soon. The free test works now.'},503);
  const id=rnd(26);await db.prepare("INSERT INTO pk_orders(id,status,created,prod) VALUES(?,'new',datetime('now'),?)").bind(id,wl?'wl':'permit').run();
  return J({order:id,url:link+'?reference_id='+id})}
 if(p==='/api/polar'&&q.method==='POST'){
  const raw=await q.text(),wid=q.headers.get('webhook-id')||'',ts=q.headers.get('webhook-timestamp')||'',sigs=(q.headers.get('webhook-signature')||'').split(' ').map(x=>x.split(',')[1]).filter(Boolean);
  const fail=r=>{console.log('webhook rejected:',r);return new Response('rejected: '+r,{status:400})};
  if(!env.POLAR_WEBHOOK_SECRET||!wid||!ts||!sigs.length)return fail('no signature');
  if(Math.abs(Date.now()/1000-+ts)>300)return fail('old');
  const sec=env.POLAR_WEBHOOK_SECRET.trim(),keys=[new TextEncoder().encode(sec)];try{keys.unshift(Uint8Array.from(atob(sec.replace(/^whsec_/,'')),c=>c.charCodeAt(0)))}catch(e){}
  let ok=false;for(const kb of keys){const k=await crypto.subtle.importKey('raw',kb,{name:'HMAC',hash:'SHA-256'},false,['sign']);
   const sig=btoa(String.fromCharCode(...new Uint8Array(await crypto.subtle.sign('HMAC',k,new TextEncoder().encode(wid+'.'+ts+'.'+raw)))));if(sigs.some(x=>same(x,sig)))ok=true}
  if(!ok)return fail('signature');
  const ev=JSON.parse(raw),d=ev.data||{},t=ev.type||'';
  if(!t.startsWith('order.'))return new Response('ok');
  const pid=d.product_id||(d.product||{}).id;
  if(d.status==='refunded'||d.status==='partially_refunded'||(d.refunded_amount||0)>0){await db.prepare("UPDATE pk_orders SET status='refunded' WHERE txn=?").bind(d.id||'').run();return new Response('ok')}
  if(d.status==='paid'&&(t==='order.paid'||t==='order.updated'||t==='order.created')){
   const o=await db.prepare('SELECT * FROM pk_orders WHERE id=?').bind((d.metadata||{}).reference_id||'').first();if(!o)return fail('unknown order');
   const wl=o.prod==='wl';if(!pid||pid!==(wl?env.WL_PRODUCT:env.POLAR_PRODUCT))return fail('product');
   if(o.status==='new')await db.prepare("UPDATE pk_orders SET status='paid',txn=?,code=?,paid_at=datetime('now') WHERE id=? AND status='new'").bind(d.id||'',(wl?'WL-':'PR-')+rnd(5)+'-'+rnd(5),o.id).run()}
  return new Response('ok')}
 if(p==='/pk-setup'){
  const tok=await db.prepare("SELECT v FROM pk_config WHERE k='SETUP_TOKEN'").first(),t=u.searchParams.get('t')||'';
  const page=b=>new Response('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>PassKeen setup</title><body style="font:18px/1.5 system-ui;max-width:560px;margin:40px auto;padding:0 16px">'+b+'</body></html>',{headers:{'content-type':'text/html;charset=utf-8','cache-control':'no-store'}});
  if(!tok||t.length<20||!same(t,tok.v))return page('<h1>Link expired</h1><p>This setup link has already been used or is not valid.</p>');
  if(q.method==='POST'){const f=await q.formData(),v=String(f.get('secret')||'').trim();
   if(v.length<20||v.length>300)return page('<h1>That doesn\u2019t look right</h1><p>Copy the whole secret from Polar and <a href="?t='+t+'">try again</a>.</p>');
   await db.prepare("INSERT INTO pk_config(k,v) VALUES('POLAR_WEBHOOK_SECRET',?) ON CONFLICT(k) DO UPDATE SET v=excluded.v").bind(v).run();
   await db.prepare("DELETE FROM pk_config WHERE k='SETUP_TOKEN'").run();
   return page('<h1>Saved</h1><p>The secret is stored. This link no longer works. You can close this page.</p>')}
  return page('<h1>PassKeen: save Polar webhook secret</h1><form method="post"><label>Webhook secret from Polar<br><input name="secret" type="password" autocomplete="off" required style="width:100%;font-size:18px;padding:10px;margin:8px 0"></label><button style="font-size:18px;padding:10px 20px">Save</button></form><p style="color:#555">This link works once.</p>')}
 if(p.startsWith('/api/order/')){const o=await db.prepare("SELECT * FROM pk_orders WHERE id=? AND status='paid'").bind(p.slice(11)).first();if(!o)return J({pending:true});
  const c=await db.prepare('UPDATE pk_orders SET seen=1 WHERE id=? AND seen=0').bind(o.id).run();return J({code:o.code,ref:o.txn,first:c.meta.changes===1,gads:env.GADS_SEND_TO||''})}
 if(p==='/api/bank'&&q.method==='POST'){const b=await q.json().catch(()=>({}));const raw=String(b.code||'').toUpperCase().replace(/[^A-Z0-9]/g,'').replace(/^PR/,''),dev=String(b.dev||'').slice(0,40);
  const code='PR-'+raw.slice(0,5)+'-'+raw.slice(5,10),o=raw.length===10&&await db.prepare("SELECT id FROM pk_orders WHERE code=? AND status='paid' AND coalesce(prod,'permit')='permit'").bind(code).first();
  if(!o)return J({error:"That code doesn't work. Check each letter, or email hello.swellcraft@gmail.com."},403);if(!dev)return J({error:'Reload the page and try again.'},400);
  await db.prepare('INSERT OR IGNORE INTO pk_devices(code,dev) SELECT ?1,?2 WHERE (SELECT count(*) FROM pk_devices WHERE code=?1)<5').bind(code,dev).run();
  if(!await db.prepare('SELECT 1 x FROM pk_devices WHERE code=? AND dev=?').bind(code,dev).first())return J({error:'This code is already used on five devices. Email hello.swellcraft@gmail.com for help.'},403);
  const bk=await db.prepare('SELECT json FROM pk_bank WHERE id=1').first();if(!bk)return J({error:'Something went wrong. Please try again.'},500);
  return new Response('{"code":'+JSON.stringify(code)+',"bank":'+bk.json+'}',{headers:{'content-type':'application/json','cache-control':'no-store'}})}

 if(p==='/api/wl/done'&&q.method==='POST'){const b=await q.json().catch(()=>({}));const code=String(b.code||'').toUpperCase().slice(0,20),dev=String(b.dev||'').slice(0,40);
  if(!await db.prepare("SELECT 1 x FROM pk_orders WHERE code=? AND status='paid' AND prod='wl'").bind(code).first()||!await db.prepare('SELECT 1 x FROM pk_devices WHERE code=? AND dev=?').bind(code,dev).first())return J({error:'unknown'},403);
  const n=Math.max(0,Math.min(60,b.n|0)),sc=Math.max(0,Math.min(n,b.right|0)),now=Date.now();
  await db.prepare("INSERT INTO pk_tests(id,code,dev,state,started,finished,n,score,secs,pass) VALUES(?,?,?,'WL',?,?,?,?,?,0)").bind(rnd(12),code,dev,now,now,n,sc,Math.max(0,Math.min(3600,b.secs|0))).run();return J({ok:true})}
 if(p==='/api/wl/bank'&&q.method==='POST'){const b=await q.json().catch(()=>({}));const raw=String(b.code||'').toUpperCase().replace(/[^A-Z0-9]/g,'').replace(/^WL/,''),dev=String(b.dev||'').slice(0,40);
  const code='WL-'+raw.slice(0,5)+'-'+raw.slice(5,10),o=raw.length===10&&await db.prepare("SELECT id FROM pk_orders WHERE code=? AND status='paid' AND prod='wl'").bind(code).first();
  if(!o)return J({error:"That code doesn't work. Check each letter, or email hello.swellcraft@gmail.com."},403);if(!dev)return J({error:'Reload the page and try again.'},400);
  await db.prepare('INSERT OR IGNORE INTO pk_devices(code,dev) SELECT ?1,?2 WHERE (SELECT count(*) FROM pk_devices WHERE code=?1)<5').bind(code,dev).run();
  if(!await db.prepare('SELECT 1 x FROM pk_devices WHERE code=? AND dev=?').bind(code,dev).first())return J({error:'This code is already used on five devices. Email hello.swellcraft@gmail.com for help.'},403);
  const bk=await db.prepare('SELECT json FROM pk_bank WHERE id=2').first();if(!bk)return J({error:'Something went wrong. Please try again.'},500);
  return new Response('{"code":'+JSON.stringify(code)+',"bank":'+bk.json+'}',{headers:{'content-type':'application/json','cache-control':'no-store'}})}

 // ---- Pass guarantee: server-recorded full practice tests and claims ----
 if(p==='/api/mockstart'&&q.method==='POST'){const b=await q.json().catch(()=>({}));const d=await dev(db,b);if(!d)return J({error:'no access'},403);
  if(!['CA','TX','FL','NY'].includes(b.state))return J({error:'state'},400);const id=rnd(20);
  await db.prepare("INSERT INTO pk_tests(id,code,dev,state,started) VALUES(?,?,?,?,?)").bind(id,d,String(b.dev).slice(0,40),b.state,Date.now()).run();return J({id})}
 if(p==='/api/mockend'&&q.method==='POST'){const b=await q.json().catch(()=>({}));const d=await dev(db,b);if(!d)return J({error:'no access'},403);
  const t=await db.prepare("SELECT * FROM pk_tests WHERE id=? AND code=? AND finished IS NULL").bind(String(b.id||''),d).first();if(!t)return J({error:'unknown test'},400);
  const bank=JSON.parse((await db.prepare('SELECT json FROM pk_bank WHERE id=1').first()).json),S=bank.ST[t.state],A=Array.isArray(b.answers)?b.answers.slice(0,200):[];
  const seen=new Set();let score=0,signs=0,signOk=0,valid=0;
  for(const [qid,pick] of A){if(typeof qid!=='string'||seen.has(qid))continue;seen.add(qid);const m=qid.match(/^(s|w|c|CA|TX|FL|NY)(\d+)$/);if(!m)continue;const i=+m[2];let right=null,sign=false;
   if(m[1]==='s'&&bank.SIGNS[i]){right=pick===bank.SIGNS[i][1];sign=true}else if(m[1]==='w'&&bank.SIGNS[i]){right=pick===0;sign=true}else if(m[1]==='c'&&bank.CORE[i])right=pick===bank.CORE[i][2];else if(m[1]===t.state&&S.q[i])right=pick===S.q[i][2];
   if(right===null)continue;valid++;if(right)score++;if(sign){signs++;if(right)signOk++}}
  const secs=Math.round((Date.now()-t.started)/1000),okLen=valid===S.n,okTime=secs>=S.n*4,signRule=!S.signs||signOk>=S.signs[1],pass=okLen&&okTime&&score>=S.pass&&signRule?1:0;
  await db.prepare("UPDATE pk_tests SET finished=?,n=?,score=?,secs=?,pass=? WHERE id=?").bind(Date.now(),valid,score,secs,pass,t.id).run();
  const c=await db.prepare("SELECT count(*) c FROM pk_tests WHERE code=? AND state=? AND pass=1").bind(d,t.state).first();
  return J({recorded:true,pass:!!pass,score,n:valid,passes:c.c,note:okLen&&okTime?'':'This test was not counted for the pass guarantee (it must be a complete full-length test, taken at a normal pace).'})}
 if(p==='/api/progress'&&q.method==='POST'){const b=await q.json().catch(()=>({}));const d=await dev(db,b);if(!d)return J({error:'no access'},403);
  const r=await db.prepare("SELECT state,count(*) c FROM pk_tests WHERE code=? AND pass=1 GROUP BY state").bind(d).all();return J({passes:Object.fromEntries((r.results||[]).map(x=>[x.state,x.c]))})}
 if(p==='/api/claim'&&q.method==='POST'){const b=await q.json().catch(()=>({}));
  const raw=String(b.code||'').toUpperCase().replace(/[^A-Z0-9]/g,'').replace(/^PR/,''),code='PR-'+raw.slice(0,5)+'-'+raw.slice(5,10),st=String(b.state||''),em=String(b.email||'').trim().toLowerCase().slice(0,100),td=String(b.test_date||'');
  const no=m=>J({eligible:false,reason:m});
  if(raw.length!==10)return no('Enter your access code (it looks like PR-ABCDE-FGHJK).');
  if(!['CA','TX','FL','NY'].includes(st))return no('Choose the state where you took the test.');
  if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(em))return no('Enter the email you used at checkout.');
  if(!/^\d{4}-\d{2}-\d{2}$/.test(td))return no('Enter the date of your official test.');
  const o=await db.prepare("SELECT * FROM pk_orders WHERE code=?").bind(code).first();if(!o)return no("We can't find that access code.");
  if(o.status==='refunded')return no('This purchase has already been refunded.');if(o.status!=='paid')return no("We can't find a completed payment for that code.");
  if(await db.prepare("SELECT 1 x FROM pk_claims WHERE code=?").bind(code).first())return no('A claim already exists for this purchase. Email hello.swellcraft@gmail.com if you need help.');
  const tdms=Date.parse(td+'T23:59:59Z'),paid=Date.parse(o.paid_at.replace(' ','T')+'Z'),now=Date.now(),D=86400000;
  if(tdms<paid)return no('The official test must be taken after you bought full access.');
  if(tdms>now+D)return no('The test date can’t be in the future.');
  if(tdms-paid>60*D)return no('The guarantee covers an official test taken within 60 days of buying.');
  if(now-tdms>30*D)return no('Claims must be made within 30 days of the official test.');
  const c=await db.prepare("SELECT count(*) c FROM pk_tests WHERE code=? AND state=? AND pass=1 AND finished<=?").bind(code,st,tdms).first();
  if(c.c<3)return no(`You passed ${c.c} of the 3 full ${st} practice tests needed before your test date, so this purchase isn't covered. You can still ask for a normal refund within 7 days of buying.`);
  const id='CL-'+rnd(6);await db.prepare("INSERT INTO pk_claims(id,code,state,test_date,email,status,created) VALUES(?,?,?,?,?,'awaiting proof',datetime('now'))").bind(id,code,st,td,em).run();
  return J({eligible:true,claim:id,passes:c.c})}
 if(p.startsWith('/api/'))return J({error:'Not found'},404);
 }catch(e){console.log('pk error',p,e.message);return J({error:'Something went wrong. Please try again.'},500)}
 if(p.startsWith('/pk/'))return new Response('Not found',{status:404});
 // California ad landing page (matches the ad's display path passkeen.com/california/permit-test): same app, California in the static HTML
 if(/^\/california(\/permit-test)?\/?$/i.test(p)&&p!=='/california/permit-test/')return Response.redirect('https://passkeen.com/california/permit-test/'+u.search,301);
 let r;
 if(p==='/california/permit-test/'){
  const base=await env.ASSETS.fetch(new Request(new URL('/pk/',u.origin),{headers:q.headers}));let n=0;
  const hp=['Take a free 10-question California permit practice test, written from the California Driver’s Handbook. No sign-up.','Independent study aid, not part of the California DMV · $19 once, no subscription · 7-day refund'];
  r=new HTMLRewriter()
   .on('html',{element(e){e.setAttribute('data-st','CA')}})
   .on('title',{element(e){e.setInnerContent('California Permit Practice Test | Free CA DMV Written Test Check | PassKeen')}})
   .on('meta[name="description"]',{element(e){e.setAttribute('content','Free California permit practice test: 10 questions written from the California Driver’s Handbook, answers explained. Full access $19 once, no subscription. Not affiliated with the DMV.')}})
   .on('head',{element(e){e.append('<link rel="canonical" href="https://passkeen.com/california/permit-test/">',{html:true})}})
   .on('h1',{element(e){e.setInnerContent('Would you pass your California permit test today?')}})
   .on('#hero p',{element(e){if(n<hp.length)e.setInnerContent(hp[n]);n++}})
   .transform(base);
 }else r=await env.ASSETS.fetch(new Request(new URL('/pk'+p+u.search,u.origin),q));
 if(env.GADS_ID&&r.ok&&(r.headers.get('content-type')||'').includes('html')){const g=`<script async src="https://www.googletagmanager.com/gtag/js?id=${env.GADS_ID}"></script><script>window.dataLayer=[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','${env.GADS_ID}')</script>`;return new HTMLRewriter().on('head',{element(e){e.append(g,{html:true})}}).transform(r)}
 return r}
// Owner upload of the full question bank: POST /api/pk-bank with header x-key matching pk_admin.key (set in D1, never in this repo).
export async function passkeenBank(q,env){
 if(q.method!=='POST')return J({error:'method'},405);
 const row=await env.DB.prepare('SELECT key FROM pk_admin WHERE id=1').first(),k=q.headers.get('x-key')||'';
 if(!row||row.key.length<32||!same(row.key,k))return J({error:'no'},403);
 const t=await q.text();let b;try{b=JSON.parse(t)}catch(e){return J({error:'bad json'},400)}
 if(new URL(q.url).searchParams.get('id')==='2'){if(!Array.isArray(b.Q)||b.Q.length<100||!Array.isArray(b.SIMS))return J({error:'bad shape'},400);
  await env.DB.prepare("INSERT OR REPLACE INTO pk_bank(id,json,updated) VALUES(2,?,datetime('now'))").bind(t).run();return J({ok:true,questions:b.Q.length,sims:b.SIMS.length})}
 if(!Array.isArray(b.SIGNS)||!Array.isArray(b.CORE)||!b.ST||!['CA','TX','FL','NY'].every(s=>b.ST[s]&&Array.isArray(b.ST[s].q)))return J({error:'bad shape'},400);
 await env.DB.prepare("INSERT OR REPLACE INTO pk_bank(id,json,updated) VALUES(1,?,datetime('now'))").bind(t).run();
 return J({ok:true,states:Object.fromEntries(Object.entries(b.ST).map(([s,x])=>[s,x.q.length])),core:b.CORE.length,signs:b.SIGNS.length})}
