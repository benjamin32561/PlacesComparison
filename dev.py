"""Start the Places API and web app for development.

    conda run -n places python dev.py          # or run dev.py with the places environment's own python

API: http://127.0.0.1:8710 (uvicorn, reloads on code changes; data changes are picked up per request).
Web: http://127.0.0.1:5180 (Vite; proxies /api to the API).
Ctrl+C stops both.
"""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
API_PORT = int(os.environ.get("PLACES_API_PORT", "8710"))


def main() -> int:
    """Run the API and the web dev server until either exits or Ctrl+C.

    Returns
    -------
    int
        0 on Ctrl+C, else the exit code of the process that stopped first.

    Raises
    ------
    SystemExit
        npm is not on PATH, or ``web/node_modules`` is missing.
    """
    npm = shutil.which("npm")
    if not npm:
        raise SystemExit("npm is not on PATH; install Node.js 22.")
    if not (ROOT / "web" / "node_modules").exists():
        raise SystemExit("Run `npm install` in web/ first.")
    env = dict(os.environ, VITE_API_PROXY=f"http://127.0.0.1:{API_PORT}")
    procs = [
        subprocess.Popen([sys.executable, "-m", "uvicorn", "places_api.main:app", "--port", str(API_PORT), "--reload", "--reload-dir", "places_api"],
                         cwd=ROOT / "api", env=env),
        subprocess.Popen([npm, "run", "dev"], cwd=ROOT / "web", env=env, shell=os.name == "nt"),
    ]
    print(f"Places: web http://127.0.0.1:5180  api http://127.0.0.1:{API_PORT}/api/health  (Ctrl+C stops both)")
    try:
        while all(p.poll() is None for p in procs):
            time.sleep(0.5)
        return next(p.returncode for p in procs if p.poll() is not None) or 0
    except KeyboardInterrupt:
        return 0
    finally:
        for p in procs:
            if p.poll() is None:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
                else:
                    p.send_signal(signal.SIGINT)


if __name__ == "__main__":
    sys.exit(main())
