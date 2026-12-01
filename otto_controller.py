#!/usr/bin/env python3
"""
OTTO CONTROLLER v10.0 — UGC Business Automation Beast
Full orchestration: health · trigger · status · auto-cycle · dashboard API
Connects: ai-ugc :8100 → Planlife webhook :8000 → video-builder :8001
"""

import os
import json
import time
import threading
import traceback
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
import requests

# ── Config ──────────────────────────────────────────────────────────────────
CONTENT_URL   = os.environ.get("CONTENT_URL",   "http://127.0.0.1:8100")
WEBHOOK_URL   = os.environ.get("WEBHOOK_URL",   "http://127.0.0.1:8000")
VIDEO_URL     = os.environ.get("VIDEO_URL",     "http://127.0.0.1:8001")
CYCLE_SEC     = int(os.environ.get("OTTO_CYCLE_SEC", "120"))
AUTO_TRIGGER  = os.environ.get("OTTO_AUTO_TRIGGER", "0") == "1"
DEFAULT_TOPIC = os.environ.get("OTTO_DEFAULT_TOPIC", "morning routine tips")
DEFAULT_PLAT  = os.environ.get("OTTO_DEFAULT_PLATFORM", "tiktok")
PORT          = int(os.environ.get("OTTO_PORT", "8200"))
HOST          = os.environ.get("OTTO_HOST", "127.0.0.1")

STATUS_FILE   = Path("otto_status.json")
HISTORY_FILE  = Path("otto_history.json")
LOG_FILE      = Path("otto_auto.log")
MAX_HISTORY   = 50

app = Flask(__name__, static_folder=".")

# ── State ───────────────────────────────────────────────────────────────────
state = {
    "online": True,
    "cycle": 0,
    "last_update": None,
    "services": {},
    "last_run": None,
    "last_error": None,
    "auto_mode": AUTO_TRIGGER,
    "version": "10.0",
}

def log(msg: str):
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, "a") as f:
            f.write(line + "\n")
    except Exception:
        pass

def save_status():
    data = {
        **state,
        "last_update": datetime.now().isoformat(),
        "pipeline": {
            "content_agent": f"{CONTENT_URL}",
            "webhook": f"{WEBHOOK_URL}",
            "video_builder": f"{VIDEO_URL}",
            "goal": "script → video → ready for posting",
        },
    }
    try:
        STATUS_FILE.write_text(json.dumps(data, indent=2))
    except Exception as e:
        log(f"status write failed: {e}")
    return data

def append_history(entry: dict):
    try:
        hist = []
        if HISTORY_FILE.exists():
            hist = json.loads(HISTORY_FILE.read_text())
        hist.insert(0, entry)
        hist = hist[:MAX_HISTORY]
        HISTORY_FILE.write_text(json.dumps(hist, indent=2))
    except Exception as e:
        log(f"history write failed: {e}")

def check_service(name: str, url: str, timeout: float = 3.0) -> dict:
    try:
        r = requests.get(f"{url}/health", timeout=timeout)
        ok = r.status_code == 200
        body = r.json() if ok else {}
        return {"name": name, "url": url, "ok": ok, "status_code": r.status_code, "body": body}
    except Exception as e:
        return {"name": name, "url": url, "ok": False, "error": str(e)[:200]}

def health_all() -> dict:
    services = {
        "content": check_service("content-agent", CONTENT_URL),
        "webhook": check_service("webhook-listener", WEBHOOK_URL),
        "video":   check_service("video-builder", VIDEO_URL),
    }
    state["services"] = services
    all_ok = all(s.get("ok") for s in services.values())
    return {"all_ok": all_ok, "services": services}

def run_pipeline(topic: str = None, platform: str = None) -> dict:
    topic = topic or DEFAULT_TOPIC
    platform = platform or DEFAULT_PLAT
    started = datetime.now().isoformat()
    log(f"PIPELINE START topic={topic} platform={platform}")

    result = {
        "started": started,
        "topic": topic,
        "platform": platform,
        "steps": {},
        "status": "running",
    }

    # 1. Health gate
    h = health_all()
    result["steps"]["health"] = h
    if not h["all_ok"]:
        missing = [k for k, v in h["services"].items() if not v.get("ok")]
        result["status"] = "error"
        result["error"] = f"Services down: {missing}"
        state["last_error"] = result["error"]
        log(result["error"])
        append_history(result)
        save_status()
        return result

    # 2. Generate content
    try:
        r = requests.post(
            f"{CONTENT_URL}/generate",
            json={"topic": topic, "platform": platform},
            timeout=30,
        )
        data = r.json()
        result["steps"]["content"] = data
        if data.get("status") != "ok":
            raise RuntimeError(data.get("reason", "content generate failed"))
        content = data.get("content", {})
        script = content.get("script") or f"Create something great about {topic}."
        title  = content.get("topic") or topic
        caption = content.get("caption", "")
        log(f"Content OK — title={title}")
    except Exception as e:
        result["status"] = "error"
        result["error"] = f"Content step: {e}"
        state["last_error"] = result["error"]
        log(result["error"])
        append_history(result)
        save_status()
        return result

    # 3. Build video via webhook
    try:
        r = requests.post(
            f"{WEBHOOK_URL}/webhook",
            json={"title": title, "script": script, "caption": caption, "platform": platform},
            timeout=180,
        )
        data = r.json()
        result["steps"]["video"] = data
        if data.get("status") != "ok":
            raise RuntimeError(data.get("reason", "video build failed"))
        log(f"Video OK — {data.get('filename')} ({data.get('size_bytes', 0)} bytes)")
        result["status"] = "ok"
        result["filename"] = data.get("filename")
        result["path"] = data.get("path")
        result["duration_sec"] = data.get("duration_sec")
    except Exception as e:
        result["status"] = "error"
        result["error"] = f"Video step: {e}"
        state["last_error"] = result["error"]
        log(result["error"])
        append_history(result)
        save_status()
        return result

    result["finished"] = datetime.now().isoformat()
    state["last_run"] = result
    state["last_error"] = None
    append_history(result)
    save_status()
    log(f"PIPELINE SUCCESS → {result.get('filename')}")
    return result

# ── Routes ──────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/health")
def health():
    h = health_all()
    return jsonify({
        "status": "ok" if state["online"] else "offline",
        "service": "otto-controller",
        "version": state["version"],
        "all_services_ok": h["all_ok"],
        "services": h["services"],
        "cycle": state["cycle"],
        "auto_mode": state["auto_mode"],
    })

@app.route("/status")
def status():
    save_status()
    hist = []
    try:
        if HISTORY_FILE.exists():
            hist = json.loads(HISTORY_FILE.read_text())[:10]
    except Exception:
        pass
    return jsonify({
        **state,
        "history": hist,
        "config": {
            "content_url": CONTENT_URL,
            "webhook_url": WEBHOOK_URL,
            "video_url": VIDEO_URL,
            "cycle_sec": CYCLE_SEC,
            "default_topic": DEFAULT_TOPIC,
            "default_platform": DEFAULT_PLAT,
        },
    })

@app.route("/trigger", methods=["POST"])
def trigger():
    data = request.get_json(silent=True) or {}
    topic = data.get("topic") or DEFAULT_TOPIC
    platform = data.get("platform") or DEFAULT_PLAT
    result = run_pipeline(topic, platform)
    return jsonify(result), 200 if result["status"] == "ok" else 502

@app.route("/pipeline", methods=["POST"])
def pipeline():
    return trigger()

@app.route("/auto", methods=["POST"])
def toggle_auto():
    data = request.get_json(silent=True) or {}
    if "enable" in data:
        state["auto_mode"] = bool(data["enable"])
    else:
        state["auto_mode"] = not state["auto_mode"]
    log(f"Auto mode → {state['auto_mode']}")
    save_status()
    return jsonify({"auto_mode": state["auto_mode"]})

@app.route("/history")
def history():
    try:
        if HISTORY_FILE.exists():
            return jsonify(json.loads(HISTORY_FILE.read_text()))
    except Exception:
        pass
    return jsonify([])

# ── Background loop ─────────────────────────────────────────────────────────
def background_loop():
    log("OTTO CONTROLLER v10.0 STARTED")
    log(f"Content={CONTENT_URL}  Webhook={WEBHOOK_URL}  Video={VIDEO_URL}")
    log(f"Cycle={CYCLE_SEC}s  AutoTrigger={AUTO_TRIGGER}")
    save_status()

    while state["online"]:
        state["cycle"] += 1
        log(f"Cycle {state['cycle']} — health check")
        h = health_all()
        save_status()

        if state["auto_mode"] and h["all_ok"]:
            log("Auto-trigger firing")
            try:
                run_pipeline()
            except Exception as e:
                log(f"Auto pipeline exception: {e}")
                traceback.print_exc()

        time.sleep(CYCLE_SEC)

def main():
    t = threading.Thread(target=background_loop, daemon=True)
    t.start()
    log(f"Otto API listening on {HOST}:{PORT}")
    app.run(host=HOST, port=PORT, threaded=True)

if __name__ == "__main__":
    main()
