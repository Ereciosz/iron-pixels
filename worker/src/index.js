// Iron Pixels co-op helper (Cloudflare Worker + one Durable Object class).
// Two jobs only:
//   1. Room codes: the host leaves its WebRTC "offer" under a short code, the guest picks it up
//      and leaves an "answer". After that the browsers talk directly; this Worker is out of the loop.
//   2. TURN credentials: hands out short-lived Cloudflare TURN logins so the long-term TURN key
//      never ends up inside the game's HTML.
//
// Routes
//   GET  /turn               -> { iceServers: [...] }          (STUN only if TURN secrets are not set)
//   POST /room   {offer}     -> { code }                        (creates a room, valid 10 minutes)
//   GET  /room/CODE          -> { offer }
//   POST /room/CODE/answer {answer} -> { ok: true }
//   GET  /room/CODE/answer   -> { answer }  (null until the guest answered)
//
// Secrets (wrangler secret put ...), pick ONE TURN source:
//   TURN_CREDENTIALS_URL                       (any provider that serves iceServers over HTTP, e.g. Metered)
//   TURN_URLS + TURN_USERNAME + TURN_CREDENTIAL (any provider with a fixed login)
//   TURN_KEY_ID + TURN_KEY_API_TOKEN           (Cloudflare Realtime TURN, may cost money)
// Optional var: ALLOWED_ORIGINS = "https://yourname.github.io"  (comma separated, default "*")

const ALPHABET = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';   // no 0/O, 1/I/L
const CODE_LEN = 4;
const ROOM_TTL_MS = 10 * 60 * 1000;
const MAX_BODY = 32 * 1024;
const STUN_ONLY = [{ urls: ['stun:stun.cloudflare.com:3478', 'stun:stun.l.google.com:19302'] }];

function corsHeaders(req, env) {
  const origin = req.headers.get('Origin') || '';
  const allowed = (env.ALLOWED_ORIGINS || '*').split(',').map(s => s.trim()).filter(Boolean);
  const ok = allowed.includes('*') || allowed.includes(origin);
  return {
    ok,
    headers: {
      'Access-Control-Allow-Origin': allowed.includes('*') ? '*' : (ok ? origin : allowed[0]),
      'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
      'Access-Control-Max-Age': '86400',
      'Vary': 'Origin'
    }
  };
}
const json = (data, status, headers) => new Response(JSON.stringify(data), { status, headers: { ...headers, 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

async function readBody(req) {
  const text = await req.text();
  if (text.length > MAX_BODY) throw new Error('too large');
  return JSON.parse(text || '{}');
}

async function turnServers(env) {
  // any provider, option A: a credentials URL that returns iceServers (for example Metered: https://APP.metered.live/api/v1/turn/credentials?apiKey=KEY)
  if (env.TURN_CREDENTIALS_URL) {
    try {
      const r = await fetch(env.TURN_CREDENTIALS_URL);
      if (r.ok) { const d = await r.json(), list = Array.isArray(d) ? d : Array.isArray(d.iceServers) ? d.iceServers : [d.iceServers].filter(Boolean); if (list.length) return [...STUN_ONLY, ...list]; }
    } catch (e) {}
  }
  // any provider, option B: fixed login. TURN_URLS is comma separated, for example "turn:host:3478,turns:host:5349?transport=tcp"
  if (env.TURN_URLS && env.TURN_USERNAME && env.TURN_CREDENTIAL) {
    return [...STUN_ONLY, { urls: env.TURN_URLS.split(',').map(u => u.trim()).filter(Boolean), username: env.TURN_USERNAME, credential: env.TURN_CREDENTIAL }];
  }
  if (!env.TURN_KEY_ID || !env.TURN_KEY_API_TOKEN) return STUN_ONLY;
  const r = await fetch(`https://rtc.live.cloudflare.com/v1/turn/keys/${env.TURN_KEY_ID}/credentials/generate-ice-servers`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${env.TURN_KEY_API_TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ ttl: 3600 })
  });
  if (!r.ok) return STUN_ONLY;
  const data = await r.json();
  const list = Array.isArray(data.iceServers) ? data.iceServers : [data.iceServers];
  // browsers block port 53, so drop those URLs (Cloudflare documents this)
  return list.map(s => ({ ...s, urls: [].concat(s.urls).filter(u => !/:53(\?|$)/.test(u)) })).filter(s => s.urls.length);
}

export default {
  async fetch(req, env) {
    const { ok, headers } = corsHeaders(req, env);
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers });
    if (!ok) return json({ error: 'origin not allowed' }, 403, headers);
    const url = new URL(req.url), parts = url.pathname.split('/').filter(Boolean);
    try {
      if (parts[0] === 'turn' && req.method === 'GET') return json({ iceServers: await turnServers(env) }, 200, headers);

      if (parts[0] === 'room') {
        if (parts.length === 1 && req.method === 'POST') {
          const body = await readBody(req);
          if (typeof body.offer !== 'string') return json({ error: 'missing offer' }, 400, headers);
          for (let attempt = 0; attempt < 8; attempt++) {
            let code = ''; const rnd = crypto.getRandomValues(new Uint8Array(CODE_LEN));
            for (const b of rnd) code += ALPHABET[b % ALPHABET.length];
            const stub = env.ROOMS.get(env.ROOMS.idFromName(code));
            const r = await stub.fetch('https://room/create', { method: 'POST', body: JSON.stringify({ offer: body.offer }) });
            if (r.status === 200) return json({ code }, 200, headers);
          }
          return json({ error: 'no free code, try again' }, 503, headers);
        }
        const code = (parts[1] || '').toUpperCase();
        if (!/^[A-Z0-9]{4}$/.test(code)) return json({ error: 'bad code' }, 400, headers);
        const stub = env.ROOMS.get(env.ROOMS.idFromName(code));
        let r;
        if (parts.length === 2 && req.method === 'GET') r = await stub.fetch('https://room/offer');
        else if (parts[2] === 'answer' && req.method === 'POST') {
          const body = await readBody(req);
          if (typeof body.answer !== 'string') return json({ error: 'missing answer' }, 400, headers);
          r = await stub.fetch('https://room/answer', { method: 'POST', body: JSON.stringify({ answer: body.answer }) });
        } else if (parts[2] === 'answer' && req.method === 'GET') r = await stub.fetch('https://room/answer');
        else return json({ error: 'not found' }, 404, headers);
        return json(await r.json(), r.status, headers);
      }
      return json({ ok: true, name: 'iron-pixels-coop' }, 200, headers);
    } catch (e) {
      return json({ error: String(e.message || e) }, 400, headers);
    }
  }
};

// One Durable Object per room code: holds the offer and the answer for 10 minutes, then deletes itself.
export class Room {
  constructor(state) { this.state = state; }
  async fetch(req) {
    const path = new URL(req.url).pathname, st = this.state.storage, now = Date.now();
    let room = await st.get('room');
    if (room && now - room.t > ROOM_TTL_MS) { await st.deleteAll(); room = null; }
    const reply = (d, s = 200) => new Response(JSON.stringify(d), { status: s });
    if (path === '/create') {
      if (room) return reply({ error: 'taken' }, 409);
      const { offer } = JSON.parse(await req.text());
      await st.put('room', { offer, answer: null, t: now });
      await st.setAlarm(now + ROOM_TTL_MS);
      return reply({ ok: true });
    }
    if (!room) return reply({ error: 'room not found or expired' }, 404);
    if (path === '/offer') return reply({ offer: room.offer });
    if (path === '/answer' && req.method === 'POST') {
      if (room.answer) return reply({ error: 'room already joined' }, 409);
      room.answer = JSON.parse(await req.text()).answer; await st.put('room', room);
      return reply({ ok: true });
    }
    if (path === '/answer') return reply({ answer: room.answer });
    return reply({ error: 'not found' }, 404);
  }
  async alarm() { await this.state.storage.deleteAll(); }
}
