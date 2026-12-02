"""Process environment preparation shared by the desktop shell and the server.

Kept free of GUI imports so the server bundle never pulls in tkinter/WebView2.
"""
from __future__ import annotations

import os
import secrets
from pathlib import Path


def default_data_dir() -> Path:
    """Where shop data lives.

    ``POS_DATA_ROOT`` allows a portable or custom installation (a USB stick, a
    second drive, a locked-down profile). Otherwise the per-user application data
    folder is used, which survives uninstall and reinstall.
    """
    override = (os.environ.get("POS_DATA_ROOT") or "").strip()
    if override:
        return Path(override).expanduser()
    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        raise RuntimeError("Windows did not provide a local application-data folder.")
    return Path(local_app_data) / "AlMubarak" / "POS"


def prepare_environment(data_dir=None):
    if data_dir is None:
        data_dir = default_data_dir()

    root = Path(data_dir).resolve()
    for folder in ("instance", "backups", "logs"):
        (root / folder).mkdir(parents=True, exist_ok=True)

    # Fail with an actionable message instead of a stack trace if the folder is
    # read-only (managed profile, locked drive, or restrictive permissions).
    probe = root / ".write-probe"
    try:
        probe.write_text("ok", encoding="ascii")
        probe.unlink()
    except OSError as exc:
        raise RuntimeError(
            "مجلد بيانات التطبيق غير قابل للكتابة:\n%s\n\n%s" % (root, exc)
        )

    secret_path = root / "secret.key"
    try:
        with secret_path.open("x", encoding="ascii") as secret_file:
            secret_file.write(secrets.token_hex(32))
    except FileExistsError:
        pass

    secret = secret_path.read_text(encoding="ascii").strip()
    if len(secret) < 64:
        raise RuntimeError("The local application secret is missing or invalid.")

    os.environ["SECRET_KEY"] = secret
    os.environ["DATABASE_URL"] = "sqlite:///" + (root / "instance" / "pos.db").as_posix()
    os.environ["POS_DATA_DIR"] = str(root)
    return root
