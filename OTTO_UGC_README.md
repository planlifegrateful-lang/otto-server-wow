# OTTO v10 × UGC Business OS — 10/10 Automation

Otto is the **production controller** for your full UGC content machine.

**Goal:** topic → script → real MP4 → ready for posting  
Fully automatic. One command. Live dashboard.

---

## Architecture

```
ai-ugc :8100          →  zero-API content (hooks, scripts, captions)
        ↓
Planlife :8000        →  webhook listener
        ↓
Planlife :8001        →  video builder (Pillow + espeak + ffmpeg)
        ↓
Otto :8200            →  orchestrator + live dashboard + auto-cycle
        ↓
./output/*.mp4        →  ready to post
```

## One-command start (recommended)

```bash
git clone https://github.com/planlifegrateful-lang/otto-server-wow.git
cd otto-server-wow
bash start_otto_stack.sh
```

This will:
1. Clone Planlife + ai-ugc if missing
2. Spin up content-agent, video-builder, webhook, Otto
3. Open dashboard at http://127.0.0.1:8200

## Manual / existing installs

```bash
# 1. Start video pipeline
cd ~/Planlife-agent0-openmanus && bash OpenManus/start-native.sh

# 2. Start Otto
cd ~/otto-server-wow
python3 -m venv venv && source venv/bin/activate
pip install flask requests
python otto_controller.py
```

## API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Live dashboard |
| `/health` | GET | Otto + all services health |
| `/status` | GET | Full state + last 10 runs |
| `/trigger` | POST | Run full pipeline `{topic, platform}` |
| `/auto` | POST | Toggle auto-mode |
| `/history` | GET | Run history |

### Example trigger
```bash
curl -X POST http://127.0.0.1:8200/trigger \
  -H "Content-Type: application/json" \
  -d '{"topic":"morning routine","platform":"tiktok"}'
```

## Env vars

| Var | Default | Purpose |
|-----|---------|---------|
| `CONTENT_URL` | http://127.0.0.1:8100 | ai-ugc |
| `WEBHOOK_URL` | http://127.0.0.1:8000 | Planlife webhook |
| `VIDEO_URL` | http://127.0.0.1:8001 | video builder |
| `OTTO_PORT` | 8200 | Otto listen port |
| `OTTO_CYCLE_SEC` | 120 | Background health cycle |
| `OTTO_AUTO_TRIGGER` | 0 | Auto-fire pipeline every cycle |
| `OTTO_DEFAULT_TOPIC` | morning routine tips | Default topic |
| `OTTO_DEFAULT_PLATFORM` | tiktok | Default platform |

## n8n Cloud
Import `n8n/full-pipeline-cloud.json` from Planlife-agent0-openmanus.  
Point the HTTP nodes at your public tunnel / VPS endpoints.

## Stack repos

| Repo | Role |
|------|------|
| [otto-server-wow](https://github.com/planlifegrateful-lang/otto-server-wow) | **This** — controller + dashboard |
| [Ugc-business--os](https://github.com/planlifegrateful-lang/Ugc-business--os) | React Ad Script Engine (Anthropic) |
| [ai-ugc](https://github.com/planlifegrateful-lang/ai-ugc) | Zero-API content agent |
| [Planlife-agent0-openmanus](https://github.com/planlifegrateful-lang/Planlife-agent0-openmanus) | Video pipeline |

---

**OTTO v10 ONLINE.** Whatever it takes — job done.
