// Home TURN server for Iron Pixels co-op (runs on your own PC, uses your router's port forwarding).
// Setup: see tools/README.md.   Usage:  node turn-server.js PUBLIC_IP USER PASSWORD
const Turn = require('node-turn');
const [ip, user, pass] = process.argv.slice(2);
if (!ip || !user || !pass) { console.log('Usage: node turn-server.js PUBLIC_IP USER PASSWORD'); process.exit(1); }
const PORT = 3478, MIN = 50000, MAX = 50100;
const server = new Turn({ authMech: 'long-term', credentials: { [user]: pass }, listeningPort: PORT, externalIps: ip, minPort: MIN, maxPort: MAX, debugLevel: 'WARN' });
server.start();
console.log(`TURN running. Forward UDP ${PORT} and UDP ${MIN}-${MAX} on your router to this PC.\nWorker secrets:  TURN_URLS=turn:${ip}:${PORT}   TURN_USERNAME=${user}   TURN_CREDENTIAL=(your password)`);
