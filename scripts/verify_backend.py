"""Run foundation tests, then probe a real localhost Uvicorn subprocess."""

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    python = ROOT / ".venv" / "Scripts" / "python.exe"
    preflight = subprocess.run([str(python), str(ROOT / "scripts" / "check_backend_environment.py")], cwd=ROOT)
    if preflight.returncode:
        raise SystemExit("Environment preflight failed; tests and live startup were not run.")
    run_dir = ROOT / ".cache" / "verification" / uuid4().hex
    run_dir.mkdir(parents=True)
    env = {key: value for key, value in os.environ.items() if not key.startswith("CHANGELENS_")}
    env["CHANGELENS_DATA_DIR"] = str(run_dir / "data")
    env["TEMP"] = env["TMP"] = str(run_dir)
    subprocess.run([str(python), "-m", "pytest", "-c", "backend/pyproject.toml", "backend/tests",
                    "--junitxml", str(run_dir / "pytest.xml")],
                   cwd=ROOT, env=env, check=True)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    # Port is released before Uvicorn starts; a rare collision fails verification.
    with (run_dir / "server.log").open("w", encoding="utf-8") as log:
        process = subprocess.Popen(
            [str(python), "-m", "uvicorn", "app.main:create_app", "--factory",
             "--app-dir", "backend", "--host", "127.0.0.1", "--port", str(port), "--no-access-log"],
            cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
        )
        try:
            # The probe is explicitly local, independent of external HTTP proxies.
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError(f"Server exited early; inspect {run_dir / 'server.log'}")
                try:
                    with opener.open(f"http://127.0.0.1:{port}/health", timeout=1) as response:
                        payload = json.load(response)
                    assert payload["status"] == "ok" and payload["database"] == "ok", payload
                    (run_dir / "verification.json").write_text(json.dumps({"tests_passed": True, "live_http": payload}, indent=2), encoding="utf-8")
                    print("Live HTTP startup check passed:", json.dumps(payload))
                    return
                except (urllib.error.URLError, TimeoutError):
                    time.sleep(0.2)
            raise RuntimeError(f"Startup timed out; inspect {run_dir / 'server.log'}")
        finally:
            if process.poll() is None:
                process.terminate()  # Stop only the child created by this script.
                process.wait(timeout=10)


if __name__ == "__main__":
    main()
