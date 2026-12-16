# Co-op server (Cloudflare Worker)

This server is optional. Without it, co-op pairs with long copy/paste codes. With it, you get **4-letter room codes** and **TURN relays**, which connect players through strict networks.

It does two small jobs:
- It holds the WebRTC offer and answer under a short code for 10 minutes. After that, the browsers talk to each other directly.
- It hands out short-lived Cloudflare TURN credentials, so the long-term key never appears in the game.

The free Cloudflare plan is more than enough.

## Setup (about 15 minutes, needs Node.js on a PC)

1. **TURN key:** in the Cloudflare dashboard go to **Realtime** (sometimes listed as Calls) → **TURN** → **Create TURN key**. Note the **Turn Token ID** and the **API Token**. The API token is shown only once.
2. **Deploy:** in this folder, run:
   ```bash
   npx wrangler login
   npx wrangler deploy
   npx wrangler secret put TURN_KEY_ID          # paste the Turn Token ID
   npx wrangler secret put TURN_KEY_API_TOKEN   # paste the API Token
   ```
   `deploy` prints the Worker's address, for example `https://iron-pixels-coop.<you>.workers.dev`.
3. **Check:** open `https://…workers.dev/turn` in a browser. You should see JSON containing `turn:` URLs.
4. **Connect the game:** in `index.html`, set `const COOP_SERVER = 'https://iron-pixels-coop.<you>.workers.dev';` and push.
5. **Lock it to your site:** in `wrangler.toml`, set `ALLOWED_ORIGINS = "https://ereciosz.github.io"` and run `npx wrangler deploy` again.

## API
| Route | Purpose |
|---|---|
| `GET /turn` | `{ iceServers }`. STUN only if the TURN secrets aren't set. |
| `POST /room {offer}` | `{ code }` (valid for 10 minutes) |
| `GET /room/CODE` | `{ offer }` |
| `POST /room/CODE/answer {answer}` | `{ ok }` |
| `GET /room/CODE/answer` | `{ answer }`, which is `null` until the guest joins |

`tests/mock_signal.js` is an in-memory copy of this API, used by `tests/coop.py`.
