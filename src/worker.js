// Swellcraft: static site + lead inbox (/api/lead -> D1). passkeen.com is served by ./passkeen.js
import { passkeen, passkeenBank } from './passkeen.js';
const MAX = 200;
const clean = (v, n = MAX) => String(v ?? '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, n);
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json' } });

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const pkh = request.headers.get('x-pk-host') || url.hostname; // passkeen.com lives in another Cloudflare account and is proxied here
    if (pkh === 'passkeen.com' || pkh === 'www.passkeen.com' || env.PK_TEST === '1') return passkeen(request, env);
    if (url.pathname === '/api/pk-bank') return passkeenBank(request, env);
    if (url.pathname === '/permit' || url.pathname.startsWith('/permit/')) return Response.redirect('https://passkeen.com/', 301);
    if (url.pathname.startsWith('/pk/')) return new Response('Not found', { status: 404 });
    if (url.pathname === '/api/lead') {
      if (request.method !== 'POST') return json({ ok: false, error: 'method' }, 405);
      let b;
      try { b = await request.json(); } catch { return json({ ok: false, error: 'bad json' }, 400); }
      if (clean(b.company)) return json({ ok: true }); // honeypot: silently drop bots
      const phone = clean(b.phone, 20).replace(/[^0-9]/g, '');
      const name = clean(b.name, 80), suburb = clean(b.suburb, 80);
      if (!/^0[6-8][0-9]{8}$/.test(phone) || !name || !suburb) return json({ ok: false, error: 'missing fields' }, 422);
      // simple duplicate guard: same phone + topic within 24h
      const dup = await env.DB.prepare(
        "SELECT id FROM leads WHERE phone=? AND topic=? AND created_at > datetime('now','-1 day') LIMIT 1"
      ).bind(phone, clean(b.topic, 80)).first();
      if (dup) return json({ ok: true, id: dup.id, duplicate: true });
      const r = await env.DB.prepare(
        `INSERT INTO leads (topic, need, extra, city, suburb, timing, owner, name, phone, gclid, page, ua, ip_country)
         VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)`
      ).bind(
        clean(b.topic, 80), clean(b.need), clean(b.extra), clean(b.city, 80), suburb, clean(b.timing, 80), clean(b.owner, 40),
        name, phone, clean(b.gclid, 300), clean(b.page, 80),
        clean(request.headers.get('user-agent'), 300), clean(request.cf && request.cf.country, 4)
      ).run();
      const id = r.meta && r.meta.last_row_id;
      // Instant hand-over: if an active client covers this topic + city, give the homeowner a
      // one-tap WhatsApp to that installer (first contact in seconds, not hours). The lead is
      // still delivered to the client by the dispatch task as a backup and logged for billing.
      const owner = clean(b.owner, 40);
      const route = await env.DB.prepare(
        "SELECT client_id, client_name, wa, min_owner FROM routes WHERE active=1 AND topic=? AND city=? LIMIT 1"
      ).bind(clean(b.topic, 80), clean(b.city, 80)).first();
      if (route && (!route.min_owner || owner.startsWith('Yes'))) {
        await env.DB.prepare("UPDATE leads SET client=?, notes='routed at submit' WHERE id=?").bind(route.client_id, id).run();
        return json({ ok: true, id, installer: { name: route.client_name, wa: route.wa } });
      }
      return json({ ok: true, id });
    }
    return env.ASSETS.fetch(request);
  }
};
