#!/usr/bin/env bash
# Safe, rootless HomeNet-AiSS LIVE_OPERATIONAL_V1 replay + API launcher.
# Starts and stops ONLY owned loopback operational-replay and operational_api
# processes. Never invokes sudo, live packet capture, nft, tc, NAT, or S8.
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
if [[ -n "${HOMENET_AISS_PYTHON:-}" ]]; then
  PYTHON_BIN="$HOMENET_AISS_PYTHON"
elif [[ -x "$ROOT_DIR/.venv/bin/python" ]]; then
  PYTHON_BIN="$ROOT_DIR/.venv/bin/python"
elif [[ -x "/home/user/Documents/homenet-aiss/.venv/bin/python" ]]; then
  PYTHON_BIN="/home/user/Documents/homenet-aiss/.venv/bin/python"
else
  PYTHON_BIN="${PYTHON:-python3}"
fi

PORT="${HOMENET_AISS_SERVER_PORT:-8000}"
RUNTIME_DIR="${HOMENET_AISS_RUNTIME_DIR:-$ROOT_DIR/runtime_data/operator}"
DB_PATH="${HOMENET_AISS_OPERATIONAL_DB:-$RUNTIME_DIR/operational_events.sqlite3}"
MODEL_PATH="${HOMENET_AISS_OPERATIONAL_MODEL:-}"
MANIFEST_PATH="${HOMENET_AISS_OPERATIONAL_MANIFEST:-}"
REPLAY_INPUT="${HOMENET_AISS_REPLAY_INPUT:-}"
REPLAY_INTERVAL_MS="${HOMENET_AISS_REPLAY_INTERVAL_MS:-25}"

API_PID_FILE="$RUNTIME_DIR/api.pid"
API_OWNER_FILE="$RUNTIME_DIR/api.owner.json"
API_LOG_FILE="$RUNTIME_DIR/api.log"

export PYTHONPATH="$ROOT_DIR/src${PYTHONPATH:+:$PYTHONPATH}"

die() { echo "homenet-aiss-operational: $*" >&2; exit 1; }

proc_starttime() {
  local pid="$1"
  "$PYTHON_BIN" - "$pid" <<'PY'
import pathlib, sys
pid = int(sys.argv[1])
text = pathlib.Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
tail = text.rsplit(")", 1)[1].split()
if tail[0] == "Z":
    raise SystemExit(1)
print(tail[19])
PY
}

api_owned() {
  [[ -s "$API_OWNER_FILE" ]] || return 1
  "$PYTHON_BIN" - "$API_OWNER_FILE" <<'PY'
import json, pathlib, sys
try:
    owner = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    pid = int(owner.get("pid", 0))
    if pid <= 0:
        raise SystemExit(1)
    text = pathlib.Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
    tail = text.rsplit(")", 1)[1].split()
    if tail[0] == "Z" or tail[19] != owner.get("starttime"):
        raise SystemExit(1)
    cmdline = " ".join(
        item.decode(errors="replace")
        for item in pathlib.Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
        if item
    )
except (OSError, ValueError, KeyError, IndexError):
    raise SystemExit(1)
if "homenet_aiss.service.operational_api" not in cmdline:
    raise SystemExit(1)
if str(owner.get("runtime_dir", "")) not in cmdline:
    raise SystemExit(1)
PY
}

clear_api_owner() { rm -f "$API_PID_FILE" "$API_OWNER_FILE"; }

port_in_use() {
  "$PYTHON_BIN" - "$PORT" <<'PY'
import socket, sys
port = int(sys.argv[1])
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.settimeout(0.3)
    in_use = sock.connect_ex(("127.0.0.1", port)) == 0
raise SystemExit(0 if in_use else 1)
PY
}

verify_inputs() {
  [[ -n "$MODEL_PATH" && -f "$MODEL_PATH" && -r "$MODEL_PATH" ]] || die "HOMENET_AISS_OPERATIONAL_MODEL is missing or unreadable"
  [[ -n "$MANIFEST_PATH" && -f "$MANIFEST_PATH" && -r "$MANIFEST_PATH" ]] || die "HOMENET_AISS_OPERATIONAL_MANIFEST is missing or unreadable"
  [[ -n "$REPLAY_INPUT" && -f "$REPLAY_INPUT" && -r "$REPLAY_INPUT" ]] || die "HOMENET_AISS_REPLAY_INPUT is missing or unreadable"
  "$PYTHON_BIN" -m homenet_aiss.operator_cli model verify --model "$MODEL_PATH" --manifest "$MANIFEST_PATH" >/dev/null
}

start_all() {
  mkdir -p "$RUNTIME_DIR"
  verify_inputs
  if api_owned; then
    die "owned operational_api already running; stop first"
  fi
  clear_api_owner
  if port_in_use; then
    die "127.0.0.1:$PORT is already in use by another process; refusing to kill unowned process"
  fi

  "$PYTHON_BIN" -m homenet_aiss.operator_cli start \
    --mode operational-replay \
    --runtime-dir "$RUNTIME_DIR" \
    --db "$DB_PATH" \
    --model "$MODEL_PATH" \
    --manifest "$MANIFEST_PATH" \
    --replay-input "$REPLAY_INPUT" \
    --replay-interval-ms "$REPLAY_INTERVAL_MS" \
    --port "$PORT"

  "$PYTHON_BIN" - "$PYTHON_BIN" "$ROOT_DIR" "$RUNTIME_DIR" "$DB_PATH" "$PORT" "$API_OWNER_FILE" "$API_PID_FILE" "$API_LOG_FILE" <<'PY'
import json, os, pathlib, subprocess, sys, time
from urllib.request import urlopen

py, root_dir, runtime_dir, db_path, port_str, owner_file, pid_file, log_file = sys.argv[1:]
port = int(port_str)
cmd = [
    py, "-m", "homenet_aiss.service.operational_api",
    "--host", "127.0.0.1",
    "--port", str(port),
    "--runtime-dir", runtime_dir,
    "--db", db_path,
]
env = dict(os.environ)
env["HOMENET_AISS_RUNTIME_DIR"] = runtime_dir
env["HOMENET_AISS_OPERATIONAL_DB"] = db_path
log_fd = os.open(log_file, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
try:
    proc = subprocess.Popen(
        cmd, cwd=root_dir, env=env,
        stdout=log_fd, stderr=log_fd,
        start_new_session=True, close_fds=True,
    )
finally:
    os.close(log_fd)

stat_text = pathlib.Path(f"/proc/{proc.pid}/stat").read_text(encoding="utf-8")
starttime = stat_text.rsplit(")", 1)[1].split()[19]
owner = {
    "pid": proc.pid,
    "starttime": starttime,
    "host": "127.0.0.1",
    "port": port,
    "runtime_dir": str(pathlib.Path(runtime_dir).resolve()),
    "db": str(pathlib.Path(db_path).resolve()),
    "command": cmd,
}
pathlib.Path(owner_file).write_text(json.dumps(owner, sort_keys=True, indent=2) + "\n", encoding="utf-8")
pathlib.Path(pid_file).write_text(f"{proc.pid}\n", encoding="utf-8")

deadline = time.monotonic() + 10.0
while time.monotonic() < deadline:
    if proc.poll() is not None:
        raise SystemExit(f"operational_api exited early with code {proc.returncode}; see {log_file}")
    try:
        with urlopen(f"http://127.0.0.1:{port}/health", timeout=0.5) as resp:
            payload = json.load(resp)
            if resp.status == 200 and payload.get("mode") == "LIVE_OPERATIONAL_V1":
                print(json.dumps({"api_pid": proc.pid, "url": f"http://127.0.0.1:{port}/", "health": payload}, sort_keys=True))
                raise SystemExit(0)
    except Exception:
        pass
    time.sleep(0.1)
raise SystemExit(f"operational_api did not become ready within 10s; see {log_file}")
PY
}

stop_all() {
  if api_owned; then
    local api_pid
    api_pid="$("$PYTHON_BIN" -c 'import json,sys; print(json.load(open(sys.argv[1]))["pid"])' "$API_OWNER_FILE")"
    kill -TERM "$api_pid" 2>/dev/null || true
    for _ in $(seq 1 50); do
      api_owned || break
      sleep 0.1
    done
    if api_owned; then
      kill -KILL "$api_pid" 2>/dev/null || true
    fi
  fi
  clear_api_owner
  "$PYTHON_BIN" -m homenet_aiss.operator_cli stop --runtime-dir "$RUNTIME_DIR"
}

status_all() {
  local api_state="STOPPED"
  if api_owned; then
    api_state="RUNNING"
  fi
  echo "API_STATE=$api_state URL=http://127.0.0.1:$PORT/ RUNTIME_DIR=$RUNTIME_DIR DB=$DB_PATH"
  "$PYTHON_BIN" -m homenet_aiss.operator_cli status --runtime-dir "$RUNTIME_DIR" || true
}

health_all() {
  "$PYTHON_BIN" -m homenet_aiss.operator_cli health --runtime-dir "$RUNTIME_DIR" --db "$DB_PATH"
  if api_owned; then
    "$PYTHON_BIN" - "$PORT" <<'PY'
import json, sys
from urllib.request import urlopen
with urlopen(f"http://127.0.0.1:{sys.argv[1]}/v1/operational/health", timeout=2.0) as resp:
    print(json.dumps(json.load(resp), sort_keys=True))
PY
  else
    die "owned operational_api is not running"
  fi
}

cmd="${1:-}"
case "$cmd" in
  verify-model) verify_inputs; echo "MODEL_VERIFIED" ;;
  start) start_all ;;
  stop) stop_all ;;
  restart) stop_all; start_all ;;
  status) status_all ;;
  health) health_all ;;
  *) die "usage: $0 {verify-model|start|stop|restart|status|health}" ;;
esac
