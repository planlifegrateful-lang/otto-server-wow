# 🚀 OTTO SERVER v10 — Max Wow Factor Real-Time Dashboard & 24/7 Automation Beast

**Production UGC automation controller.**  
One command → full stack (content → video) → live dashboard.

## Quick Start

```bash
git clone https://github.com/planlifegrateful-lang/otto-server-wow.git
cd otto-server-wow
bash start_otto_stack.sh
```

Open **http://127.0.0.1:8200**

**Security:** the dashboard binds to localhost by default. To intentionally allow access from another device on a trusted LAN, start it with `OTTO_HOST=0.0.0.0` and apply firewall/authentication controls first. Do not expose the unauthenticated `/trigger` or `/auto` endpoints to the public internet.

## What Otto does

- Health-checks content-agent, webhook, video-builder every cycle
- One-click / API trigger of the full pipeline
- Auto-mode (optional) for scheduled content generation
- Live status dashboard with real service state + history
- Writes status + history JSON for external monitoring

## Pipeline

```
ai-ugc :8100 → Planlife :8000 → Planlife :8001 → ./output/*.mp4
                    ↑
              Otto :8200 (controller + dashboard)
```

See **OTTO_UGC_README.md** for full API, env vars, and n8n integration.

## Related

| Repo | Role |
|------|------|
| [Ugc-business--os](https://github.com/planlifegrateful-lang/Ugc-business--os) | Ad Script Engine |
| [ai-ugc](https://github.com/planlifegrateful-lang/ai-ugc) | Content Agent |
| [Planlife-agent0-openmanus](https://github.com/planlifegrateful-lang/Planlife-agent0-openmanus) | Video Pipeline |
| **otto-server-wow** | Automatic Controller |

---

OTTO v10 · 10/10 · Whatever it takes.
