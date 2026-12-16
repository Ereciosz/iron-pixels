// in-memory stand-in for the Cloudflare Worker (same routes)
const http = require('http'); const rooms = {};
const H = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Content-Type': 'application/json' };
http.createServer((req, res) => {
  let body = ''; req.on('data', d => body += d); req.on('end', () => {
    const send = (s, d) => { res.writeHead(s, H); res.end(JSON.stringify(d)); };
    if (req.method === 'OPTIONS') return send(204, {});
    const p = req.url.split('?')[0].split('/').filter(Boolean);
    if (p[0] === 'turn') return send(200, { iceServers: [] });
    if (p[0] === 'room' && p.length === 1 && req.method === 'POST') { const code = 'ABCD'; rooms[code] = { offer: JSON.parse(body).offer, answer: null }; return send(200, { code }); }
    const r = rooms[(p[1] || '').toUpperCase()]; if (!r) return send(404, { error: 'room not found' });
    if (p.length === 2) return send(200, { offer: r.offer });
    if (req.method === 'POST') { r.answer = JSON.parse(body).answer; return send(200, { ok: true }); }
    return send(200, { answer: r.answer });
  });
}).listen(8787, () => console.log('mock on 8787'));
