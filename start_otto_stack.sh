#!/usr/bin/env bash
# ──────────────────────────────────────────────────────────────
# OTTO 10/10 FULL STACK LAUNCHER
# Starts: content-agent · webhook · video-builder · otto controller
# Usage:  bash start_otto_stack.sh
# ──────────────────────────────────────────────────────────────
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLANLIFE_DIR="${PLANLIFE_DIR:-$HOME/Planlife-agent0-openmanus}"
AI_UGC_DIR="${AI_UGC_DIR:-$HOME/ai-ugc}"
OUTPUT_DIR="${OUTPUT_DIR:-$PLANLIFE_DIR/output}"

echo "════════════════════════════════════════════════════"
echo "  OTTO v10 — FULL UGC AUTOMATION STACK"
echo "════════════════════════════════════════════════════"
echo "Otto root:   $ROOT"
echo "Planlife:    $PLANLIFE_DIR"
echo "ai-ugc:      $AI_UGC_DIR"
echo "Videos →     $OUTPUT_DIR"
echo ""

# ── deps ────────────────────────────────────────────────────
need() {
  if ! command -v "$1" &>/dev/null; then
    echo "ERROR: $1 missing. Install: sudo apt install ffmpeg espeak-ng fonts-dejavu-core python3-venv python3-pip"
    exit 1
  fi
}
need python3
need ffmpeg
command -v espeak-ng &>/dev/null || command -v espeak &>/dev/null || echo "WARN: espeak-ng not found — TTS will fail"

# ── clone if missing ────────────────────────────────────────
if [ ! -d "$PLANLIFE_DIR/video-builder" ]; then
  echo "Cloning Planlife-agent0-openmanus..."
  git clone --depth 1 https://github.com/planlifegrateful-lang/Planlife-agent0-openmanus.git "$PLANLIFE_DIR"
fi
if [ ! -d "$AI_UGC_DIR/content-agent" ]; then
  echo "Cloning ai-ugc..."
  git clone --depth 1 https://github.com/planlifegrateful-lang/ai-ugc.git "$AI_UGC_DIR" || { echo "ERROR: could not prepare ai-ugc; stopping instead of starting an incomplete stack." >&2; exit 1; }
fi

mkdir -p "$OUTPUT_DIR"

# ── helper ──────────────────────────────────────────────────
start_py() {
  local name="$1" dir="$2" port="$3" pkgs="$4"
  shift 4
  local envvars=("$@")

  echo "→ $name on :$port"
  cd "$dir"
  if [ ! -d venv ]; then
    python3 -m venv venv
    # shellcheck disable=SC1091
    source venv/bin/activate
    pip install --upgrade pip -q
    pip install $pkgs -q
  else
    # shellcheck disable=SC1091
    source venv/bin/activate
  fi

  # Never kill an unknown process just because it owns the requested port.
  if command -v fuser &>/dev/null && fuser -s "${port}/tcp" 2>/dev/null; then
    echo "ERROR: port ${port} is already in use. Stop the existing service yourself or choose another port." >&2
    exit 1
  fi

  nohup env "${envvars[@]}" python app.py > "/tmp/${name}.log" 2>&1 &
  echo $! > "/tmp/${name}.pid"
  echo "  PID $(cat /tmp/${name}.pid)  log=/tmp/${name}.log"
  deactivate 2>/dev/null || true
}

# ── services ────────────────────────────────────────────────
if [ ! -d "$AI_UGC_DIR/content-agent" ]; then
  echo "ERROR: content-agent is missing at $AI_UGC_DIR/content-agent. Refusing to report a partial stack as ready." >&2
  exit 1
fi
start_py "content-agent" "$AI_UGC_DIR/content-agent" 8100 "flask"

start_py "video-builder" "$PLANLIFE_DIR/video-builder" 8001 "flask pillow" \
  "OUTPUT_DIR=$OUTPUT_DIR" "PORT=8001"

start_py "webhook-listener" "$PLANLIFE_DIR/webhook-listener" 8000 "flask requests" \
  "VIDEO_BUILDER_URL=http://127.0.0.1:8001/build" "PORT=8000"

# ── Otto controller ─────────────────────────────────────────
echo "→ otto-controller on :8200"
cd "$ROOT"
if [ ! -d venv ]; then
  python3 -m venv venv
  # shellcheck disable=SC1091
  source venv/bin/activate
  pip install --upgrade pip -q
  pip install flask requests -q
else
  # shellcheck disable=SC1091
  source venv/bin/activate
fi
if command -v fuser &>/dev/null && fuser -s 8200/tcp 2>/dev/null; then
  echo "ERROR: port 8200 is already in use. Stop the existing controller yourself or choose another port." >&2
  exit 1
fi
nohup env \
  CONTENT_URL=http://127.0.0.1:8100 \
  WEBHOOK_URL=http://127.0.0.1:8000 \
  VIDEO_URL=http://127.0.0.1:8001 \
  OTTO_PORT=8200 \
  python otto_controller.py > /tmp/otto-controller.log 2>&1 &
echo $! > /tmp/otto-controller.pid
echo "  PID $(cat /tmp/otto-controller.pid)  log=/tmp/otto-controller.log"
deactivate 2>/dev/null || true

wait_health() {
  local name="$1" url="$2"
  for attempt in {1..20}; do
    if python3 -c 'import sys, urllib.request; urllib.request.urlopen(sys.argv[1] + "/health", timeout=2)' "$url" >/dev/null 2>&1; then
      echo "  OK  $name"
      return 0
    fi
    sleep 1
  done
  echo "ERROR: $name did not become healthy at $url/health. Check logs in /tmp." >&2
  return 1
}

echo ""
echo "Checking service health..."
wait_health "content-agent" "http://127.0.0.1:8100"
wait_health "video-builder" "http://127.0.0.1:8001"
wait_health "webhook-listener" "http://127.0.0.1:8000"
wait_health "otto-controller" "http://127.0.0.1:8200"

echo ""
echo "════════════════════════════════════════════════════"
echo "  ALL SYSTEMS HEALTHY"
echo "════════════════════════════════════════════════════"
echo "  Dashboard:  http://127.0.0.1:8200"
echo "  Health:     curl -s http://127.0.0.1:8200/health | jq"
echo "  Trigger:    curl -X POST http://127.0.0.1:8200/trigger \\"
echo "                -H 'Content-Type: application/json' \\"
echo "                -d '{\"topic\":\"focus tips\",\"platform\":\"tiktok\"}'"
echo ""
echo "  Videos land in: $OUTPUT_DIR"
echo "  Stop all: kill \$(cat /tmp/content-agent.pid /tmp/video-builder.pid /tmp/webhook-listener.pid /tmp/otto-controller.pid 2>/dev/null)"
echo "════════════════════════════════════════════════════"
