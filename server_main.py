"""Background HTTP server process for the desktop application.

The launcher spawns this as a hidden child process. Keeping the server in its
own process means:

* closing the POS window never kills the server that other tills depend on,
* a second window can reuse the already-running server instead of binding a
  duplicate,
* a crashed window cannot take the shop's server down with it.

It binds the LAN interface so client computers can connect, and writes its PID
to the data directory so the launcher can stop it deliberately.
"""
from __future__ import annotations

import logging
import os
import signal
import sys
from pathlib import Path


def _configure_logging(data_dir: Path) -> None:
    try:
        logging.basicConfig(
            filename=str(data_dir / "logs" / "server.log"),
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(message)s",
        )
    except OSError:
        logging.basicConfig(level=logging.INFO)


def _already_serving(port: int) -> bool:
    """True when a healthy POS already answers on this port."""
    import urllib.error
    import urllib.request

    try:
        with urllib.request.urlopen(
            "http://127.0.0.1:%d/healthz" % port, timeout=1.5
        ) as response:
            return response.status == 200
    except (OSError, urllib.error.URLError):
        return False


def _acquire_single_instance():
    """One server process per machine, distinct from the desktop window.

    Windows permits two sockets to bind the same port when SO_REUSEADDR is set,
    so the port alone is not proof of uniqueness. A named mutex is.
    """
    if not sys.platform.startswith("win"):
        return True
    import ctypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
    kernel32.CreateMutexW.restype = ctypes.c_void_p
    handle = kernel32.CreateMutexW(None, False, "Local\\AlMubarak-POS-Server")
    if not handle:
        return True
    if ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
        return None
    return handle


def main() -> int:
    from pos_env import prepare_environment

    data_dir = prepare_environment()
    _configure_logging(data_dir)

    from waitress import serve

    from app import create_app
    from app.bootstrap import migrate, migrations_dir

    host = os.environ.get("POS_BIND", "0.0.0.0")
    port = int(os.environ.get("POS_PORT", "8080"))

    # Never run a second backend: a duplicate would double-process print jobs and
    # make request routing unpredictable.
    if _already_serving(port):
        logging.info("A healthy server already answers on port %d; exiting.", port)
        return 0
    if _acquire_single_instance() is None:
        logging.info("Another server process holds the instance mutex; exiting.")
        return 0

    app = create_app()
    migrate(app, migrations_dir())

    pid_file = data_dir / "server.pid"

    def cleanup(*_args):
        try:
            pid_file.unlink()
        except OSError:
            pass

    signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))
    signal.signal(signal.SIGINT, lambda *a: sys.exit(0))

    pid_file.write_text(str(os.getpid()), encoding="ascii")
    logging.info("Listening on %s:%d (pid %d)", host, port, os.getpid())
    try:
        serve(app, host=host, port=port, threads=8)
    finally:
        cleanup()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
