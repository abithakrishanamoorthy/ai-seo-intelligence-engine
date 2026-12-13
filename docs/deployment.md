# Deploying

The stack needs a Linux server with Docker, **at least 4 GB RAM** and ports 80 and 443 open.

1. Point a domain's A record at the server.
2. ```bash
   git clone https://github.com/abithakrishanamoorthy/ai-seo-intelligence-engine.git
   cd ai-seo-intelligence-engine
   cp .env.example .env      # set DOMAIN, APP_PASSWORD and GEMINI_API_KEY
   docker compose up -d --build
   ```
3. Open `https://<your domain>` and sign in.

Caddy obtains the HTTPS certificate automatically.

## What protects the public instance
- One shared username and password on every page and API call; the app refuses to start without one.
- Six analyses or briefs per minute per visitor (bursts of 5).
- Only the proxy is published; backend, AI engine and database stay on the internal network.
- The crawler refuses private and loopback addresses.

## Not yet covered
- No individual accounts: everyone with the password shares the same history.
- A hostile DNS server could change its answer between the address check and the request (DNS rebinding).
  Block outbound traffic to private ranges at the server firewall as a second layer.
- No backups: schedule `mongodump`, or use MongoDB Atlas.
