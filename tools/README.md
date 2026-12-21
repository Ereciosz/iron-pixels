# Home TURN server (your own IP + port forwarding)

Needs: Node.js, a public IP (not behind CGNAT), and the PC switched on while you play. UDP only.

1. In `tools/`: `npm install node-turn`
2. Find your public IP (search "what is my ip"). Run: `node turn-server.js YOUR_PUBLIC_IP myuser mypassword`
3. Router: forward **UDP 3478** and **UDP 50000-50100** to this PC's LAN address. Allow `node.exe` through Windows Firewall (private and public networks).
4. In `worker/`:
   ```bash
   npx wrangler secret put TURN_URLS         # turn:YOUR_PUBLIC_IP:3478
   npx wrangler secret put TURN_USERNAME     # myuser
   npx wrangler secret put TURN_CREDENTIAL   # mypassword
   ```
5. Open `https://iron-pixels-coop.ereciosz-games.workers.dev/turn`: it must list your `turn:` URL.

Notes:
- If your IP changes, re-run step 2 and update `TURN_URLS`. A free dynamic-DNS name avoids this.
- The login is handed to every player's browser, so anyone who opens the game can use your relay. Use a throwaway password and switch the server off when you are not playing.
- Test from outside your home network (phone on mobile data), not from the same Wi-Fi.
