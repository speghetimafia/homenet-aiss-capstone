#!/usr/bin/env bash
# Safe, loopback-only HomeNet-AiSS demonstration launcher.
# This script deliberately supports only the offline demo mode.  It never
# invokes sudo, packet capture, namespace operations, firewall tools, or S8.
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
PYTHON_BIN="${HOMENET_AISS_PYTHON:-$ROOT_DIR/.venv/bin/python}"
if [[ ! -x "$PYTHON_BIN" ]]; then
  PYTHON_BIN="${PYTHON:-python3}"
fi

MODE="${HOMENET_AISS_MODE:-demo}"
PORT="${HOMENET_AISS_SERVER_PORT:-8000}"
RUNTIME_DIR="${HOMENET_AISS_DEMO_DIR:-$ROOT_DIR/.homenet-aiss-runtime}"
DB_PATH="${HOMENET_AISS_DB_PATH:-$RUNTIME_DIR/demo_events.sqlite3}"
PID_FILE="$RUNTIME_DIR/server.pid"
OWNER_FILE="$RUNTIME_DIR/server.owner"
LOG_FILE="$RUNTIME_DIR/server.log"
LAST_DEMO="$RUNTIME_DIR/last-demo.json"

export HOMENET_AISS_RESOURCE_ROOT="${HOMENET_AISS_RESOURCE_ROOT:-$ROOT_DIR}"
export PYTHONPATH="$ROOT_DIR/src${PYTHONPATH:+:$PYTHONPATH}"

die() { echo "homenet-aiss: $*" >&2; exit 1; }
require_demo_mode() {
  [[ "$MODE" == "demo" ]] || die "mode '$MODE' is not supported; only offline demo is enabled"
}
ensure_dirs() { mkdir -p "$RUNTIME_DIR"; }

run_preflight() {
  require_demo_mode
  ensure_dirs
  "$PYTHON_BIN" -m homenet_aiss.service.panel_cli --check-only --port "$PORT" --db-path "$DB_PATH"
}

proc_starttime() {
  local pid="$1"
  "$PYTHON_BIN" - "$pid" <<'PY'
import sys
pid = sys.argv[1]
with open(f"/proc/{pid}/stat", encoding="ascii") as handle:
    fields = handle.read().split()
print(fields[21])
PY
}

clear_owner() { rm -f "$PID_FILE" "$OWNER_FILE"; }

load_owner() {
  OWNER_PID=""
  OWNER_STARTTIME=""
  OWNER_PORT=""
  OWNER_DB=""
  [[ -s "$PID_FILE" && -s "$OWNER_FILE" ]] || return 1
  OWNER_PID="$(tr -d '[:space:]' <"$PID_FILE")"
  while IFS='=' read -r key value; do
    case "$key" in
      starttime) OWNER_STARTTIME="$value" ;;
      port) OWNER_PORT="$value" ;;
      db_path) OWNER_DB="$value" ;;
      *) ;;
    esac
  done <"$OWNER_FILE"
  [[ "$OWNER_PID" =~ ^[0-9]+$ && "$OWNER_STARTTIME" =~ ^[0-9]+$ && "$OWNER_PORT" =~ ^[0-9]+$ && -n "$OWNER_DB" ]]
}

pid_is_ours() {
  local pid="${1:-}" expected_starttime="${2:-}"
  [[ "$pid" =~ ^[0-9]+$ ]] || return 1
  kill -0 "$pid" 2>/dev/null || return 1
  [[ -r "/proc/$pid/cmdline" ]] || return 1
  [[ "$(readlink -f "/proc/$pid/cwd" 2>/dev/null)" == "$ROOT_DIR" ]] || return 1
  [[ "$(proc_starttime "$pid" 2>/dev/null)" == "$expected_starttime" ]] || return 1
  local command_line; command_line="$(tr '\0' ' ' <"/proc/$pid/cmdline")"
  [[ "$command_line" == *"-m homenet_aiss.service.panel_cli"* ]] || return 1
  [[ "$command_line" == *"--port $OWNER_PORT"* ]] || return 1
  [[ "$command_line" == *"--db-path $OWNER_DB"* ]]
}

read_pid() { load_owner && printf '%s' "$OWNER_PID" || true; }

owned_process() {
  load_owner && pid_is_ours "$OWNER_PID" "$OWNER_STARTTIME"
}

owner_config_matches_current() {
  [[ "$OWNER_PORT" == "$PORT" && "$OWNER_DB" == "$DB_PATH" ]]
}

health_json() {
  owned_process || die "health endpoint is not owned by this launcher"
  owner_config_matches_current || die "owned server uses a different port or database"
  "$PYTHON_BIN" - "$PORT" <<'PY'
import json, sys, urllib.request
port = int(sys.argv[1])
with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as response:
    payload = json.load(response)
if (payload.get("status"), payload.get("mode"), payload.get("action_mode")) != (
    "HEALTHY", "OFFLINE_DEMO", "SIMULATED_OFFLINE"):
    raise SystemExit("unexpected service health identity")
print(json.dumps(payload, sort_keys=True))
PY
}

wait_health() {
  local i
  for i in $(seq 1 80); do
    if ! owned_process; then return 1; fi
    if health_json >/dev/null 2>&1; then return 0; fi
    if ! kill -0 "${OWNER_PID:-}" 2>/dev/null; then return 1; fi
    sleep 0.1
  done
  return 1
}

run_demo_request() {
  "$PYTHON_BIN" - "$PORT" "$LAST_DEMO" <<'PY'
import json, sys, urllib.request
port, output = int(sys.argv[1]), sys.argv[2]
request = urllib.request.Request(
    f"http://127.0.0.1:{port}/v1/demo/run",
    data=json.dumps({"row_index": 0, "persist": True}).encode(),
    headers={"Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(request, timeout=60) as response:
    payload = json.load(response)
import os, tempfile
parent = os.path.dirname(os.path.abspath(output)) or "."
fd, temporary = tempfile.mkstemp(prefix=".last-demo-", dir=parent, text=True)
try:
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, output)
finally:
    try:
        os.unlink(temporary)
    except FileNotFoundError:
        pass
print(json.dumps({
    "event_id": payload.get("event_id"),
    "mode": payload.get("service_metadata", {}).get("mode"),
    "action_mode": payload.get("service_metadata", {}).get("action_mode"),
    "final_action": payload.get("decision_record", {}).get("final_action"),
}, sort_keys=True))
PY
}

terminate_owned() {
  owned_process || { clear_owner; return 0; }
  local pid="$OWNER_PID"
  kill -TERM "$pid" 2>/dev/null || true
  local i
  for i in $(seq 1 50); do
    if ! kill -0 "$pid" 2>/dev/null; then clear_owner; return 0; fi
    sleep 0.1
  done
  if owned_process; then
    kill -KILL "$pid" 2>/dev/null || true
    for i in $(seq 1 20); do
      if ! kill -0 "$pid" 2>/dev/null; then clear_owner; return 0; fi
      sleep 0.1
    done
  fi
  return 1
}

start() {
  require_demo_mode
  ensure_dirs
  if [[ -s "$PID_FILE" || -s "$OWNER_FILE" ]]; then
    local existing; existing="$(read_pid)"
    if owned_process; then
      owner_config_matches_current || die "owned server PID $existing is running with a different port or database; stop it first"
      wait_health || { terminate_owned || true; die "existing server PID $existing is not healthy"; }
      echo "Already running: http://127.0.0.1:$PORT/ (PID $existing)"
      return 0
    fi
    # A dead process, a PID reuse, or a foreign process never gets signalled.
    clear_owner
  fi
  run_preflight >/dev/null
  : >"$LOG_FILE"
  (cd "$ROOT_DIR" && exec "$PYTHON_BIN" -m homenet_aiss.service.panel_cli --port "$PORT" --db-path "$DB_PATH") \
    >>"$LOG_FILE" 2>&1 &
  local pid=$!
  printf '%s\n' "$pid" >"$PID_FILE"
  local starttime; starttime="$(proc_starttime "$pid" 2>/dev/null || true)"
  if [[ -z "$starttime" ]]; then
    echo "Server exited before ownership could be recorded; see $LOG_FILE" >&2
    kill "$pid" 2>/dev/null || true
    clear_owner
    return 1
  fi
  printf 'starttime=%s\nport=%s\ndb_path=%s\n' "$starttime" "$PORT" "$DB_PATH" >"$OWNER_FILE"
  if ! wait_health; then
    echo "Server failed readiness; see $LOG_FILE" >&2
    terminate_owned || true
    clear_owner
    return 1
  fi
  echo "Started offline demo: http://127.0.0.1:$PORT/ (PID $pid)"
  echo "Database: $DB_PATH"
  if ! run_demo_request; then
    echo "Offline demo request failed; see $LOG_FILE" >&2
    terminate_owned || true
    clear_owner
    return 1
  fi
}

stop() {
  local pid; pid="$(read_pid)"
  if [[ -z "$pid" ]] || ! owned_process; then
    clear_owner
    echo "Stopped (no owned demo server found)."
    return 0
  fi
  terminate_owned || die "owned demo server PID $pid did not stop; inspect $LOG_FILE"
  echo "Stopped PID $pid."
}

status() {
  local pid; pid="$(read_pid)"
  if [[ -n "$pid" ]] && owned_process; then
    echo "RUNNING pid=$pid mode=OFFLINE_DEMO action=SIMULATED_OFFLINE url=http://127.0.0.1:$PORT/"
    health_json
  else
    echo "STOPPED mode=OFFLINE_DEMO action=SIMULATED_OFFLINE"
    return 1
  fi
}

usage() {
  cat <<'EOF'
Usage: scripts/homenet-aiss.sh <provision|verify|up|status|health|logs|demo|down> [options]

Only the loopback OFFLINE_DEMO / SIMULATED_OFFLINE path is supported.
provision options: --source <trusted-attempt-001> [--device Danmini_Doorbell] [--seed 42]
EOF
}

command_name="${1:-}"
shift || true
PROVISION_SOURCE=""
PROVISION_DEVICE="Danmini_Doorbell"
PROVISION_SEED="42"
while (($#)); do
  case "$1" in
    --mode) (($# >= 2)) || die "--mode requires a value"; MODE="$2"; shift 2 ;;
    --mode=*) MODE="${1#*=}"; shift ;;
    --source) (($# >= 2)) || die "--source requires a path"; PROVISION_SOURCE="$2"; shift 2 ;;
    --source=*) PROVISION_SOURCE="${1#*=}"; shift ;;
    --device) (($# >= 2)) || die "--device requires a value"; PROVISION_DEVICE="$2"; shift 2 ;;
    --device=*) PROVISION_DEVICE="${1#*=}"; shift ;;
    --seed) (($# >= 2)) || die "--seed requires a value"; PROVISION_SEED="$2"; shift 2 ;;
    --seed=*) PROVISION_SEED="${1#*=}"; shift ;;
    *) die "unknown argument: $1" ;;
  esac
done

case "$command_name" in
  provision) [[ -n "$PROVISION_SOURCE" ]] || die "provision requires --source <trusted-attempt-001>"; require_demo_mode; "$PYTHON_BIN" -m homenet_aiss.demo.recover_artifacts "$PROVISION_SOURCE" --repo "$ROOT_DIR" --device "$PROVISION_DEVICE" --seed "$PROVISION_SEED" ;;
  verify) run_preflight ;;
  up) start ;;
  status) status ;;
  health) require_demo_mode; health_json ;;
  logs) [[ -f "$LOG_FILE" ]] && tail -n 80 "$LOG_FILE" || echo "No log yet: $LOG_FILE" ;;
  demo) require_demo_mode; pid="$(read_pid)"; owned_process || die "server is not running; run up --mode demo first"; owner_config_matches_current || die "server uses a different port or database"; wait_health; run_demo_request ;;
  down) stop ;;
  *) usage; exit 2 ;;
esac
