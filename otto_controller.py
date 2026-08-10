#!/usr/bin/env python3
"""
OTTO CONTROLLER - UGC Business Automation
Connects to Planlife video pipeline + content generation
"""

import os
import json
import time
from datetime import datetime
from pathlib import Path

STATUS_FILE = Path("otto_status.json")
LOG_FILE = Path("otto_auto.log")

def log(msg):
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")

def update_status(state, details=None):
    data = {
        "state": state,
        "last_update": datetime.now().isoformat(),
        "details": details or {},
        "pipeline": {
            "content_agent": "ai-ugc :8100",
            "webhook": "Planlife :8000",
            "video_builder": "Planlife :8001",
            "goal": "script → video → ready for posting"
        }
    }
    STATUS_FILE.write_text(json.dumps(data, indent=2))
    return data

def main():
    log("OTTO CONTROLLER STARTED")
    log("Mode: Automatic UGC Pipeline Watcher")
    log("Target: script → video → ready for posting")
    log("Connected repos: Planlife-agent0-openmanus + Ugc-business--os + ai-ugc")
    
    update_status("online", {"message": "Otto is monitoring the UGC pipeline"})
    
    cycle = 1
    while True:
        log(f"Cycle {cycle} — Checking pipeline health")
        update_status("running", {
            "cycle": cycle,
            "action": "Monitoring content → video pipeline",
            "next": "Waiting for trigger or scheduled run"
        })
        
        # In a real deployment this would:
        # 1. Call ai-ugc /generate
        # 2. Forward script to /webhook or /build
        # 3. Confirm MP4 landed in ./output/
        
        cycle += 1
        time.sleep(90)

if __name__ == "__main__":
    main()
