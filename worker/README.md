# Co-op server (Cloudflare Worker)

This server is optional. Without it, co-op pairs with long copy/paste codes. With it, you get **4-letter room codes** and **TURN relays**, which connect players through strict networks.

It does two small jobs:
- It holds the WebRTC offer and answer under a short code for 10 minutes. After that, the browsers talk to each other directly.
- It hands out short-lived Cloudflare TURN credentials, so the long-term key never appears in the game.

Room codes work on the Cloudflare free plan. **TURN is optional and may cost money** (check Cloudflare's current pricing). Without it, co-op still works on most home networks through STUN, but some strict networks (some mobile carriers, school or office Wi-Fi) won't connect.

## Setup (about 15 minutes, needs Node.js on a PC)

1. **TURN key (optional, skip it to stay free):** in the Cloudflare dashboard go to **Realtime** (sometimes listed as Calls) → **TURN** → **Create TURN key**. Note the **Turn Token ID** and the **API Token**. The API token is shown only once.
2. **Deploy:** in this folder, run:
   ```bash
   npx wrangler login
   npx wrangler deploy
   # only if you made a TURN key in step 1:
   npx wrangler secret put TURN_KEY_ID          # paste the Turn Token ID
   npx wrangler secret put TURN_KEY_API_TOKEN   # paste the API Token
   ```
   `deploy` prints the Worker's address, for example `https://iron-pixels-coop.<you>.workers.dev`.
3. **Check:** open `https://…workers.dev/turn` in a browser. You should see JSON with `stun:` URLs (and `turn:` URLs if you set the TURN secrets).
4. **Connect the game:** in `index.html`, set `const COOP_SERVER = 'https://iron-pixels-coop.<you>.workers.dev';` and push.
5. **Lock it to your site:** in `wrangler.toml`, set `ALLOWED_ORIGINS = "https://ereciosz.github.io"` and run `npx wrangler deploy` again.

## TURN from another provider (if Cloudflare TURN is not an option)
Without TURN, players on different networks often cannot connect. Any TURN provider works. Check its current free limits and terms yourself. Two ways to give the Worker the login (run in the `worker` folder; secrets apply right after `secret put`):
- **Credentials URL** (for example Metered's `https://YOURAPP.metered.live/api/v1/turn/credentials?apiKey=YOURKEY`):
  ```bash
  npx wrangler secret put TURN_CREDENTIALS_URL
  ```
- **Fixed login** (host, username, password from the provider's dashboard):
  ```bash
  npx wrangler secret put TURN_URLS          # e.g. turn:HOST:3478,turns:HOST:5349?transport=tcp
  npx wrangler secret put TURN_USERNAME
  npx wrangler secret put TURN_CREDENTIAL
  ```
Then open `<address>/turn`: it should list `turn:` URLs with a username.

## API
| Route | Purpose |
|---|---|
| `GET /turn` | `{ iceServers }`. STUN only if the TURN secrets aren't set. |
| `POST /room {offer}` | `{ code }` (valid for 10 minutes) |
| `GET /room/CODE` | `{ offer }` |
| `POST /room/CODE/answer {answer}` | `{ ok }` |
| `GET /room/CODE/answer` | `{ answer }`, which is `null` until the guest joins |

`tests/mock_signal.js` is an in-memory copy of this API, used by `tests/coop.py`.
