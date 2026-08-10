# OTTO × UGC Business OS

Otto is the automatic controller for your UGC content machine.

## Pipeline (your existing stack)

1. **Content** → `ai-ugc` (port 8100) generates script / caption
2. **Webhook** → Planlife `:8000/webhook` receives the payload
3. **Video** → Planlife `:8001/build` turns script into real MP4
4. **Output** → MP4 lands in `./output/` ready for posting

## Goal
script → video → ready for posting  
Fully automatic. You do not babysit it.

## How to run the full stack (on a real server)

```bash
# 1. Start the video pipeline
cd Planlife-agent0-openmanus
bash OpenManus/start-native.sh

# 2. Start Otto controller (watcher / future orchestrator)
python3 otto_controller.py
```

## n8n Daily Automation
Import `n8n/full-pipeline-cloud.json` into your n8n cloud.
Replace the tunnel URLs with your public endpoints.

## Status
Otto is now aware of the real UGC pipeline instead of running empty loops.
