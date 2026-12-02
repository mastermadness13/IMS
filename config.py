"""Compatibility shim.

The canonical configuration lives in :mod:`app.config`. Keeping this module lets
``create_app(config_object="config.Config")`` and existing tooling resolve the
same objects.
"""

from app.config import BASE_DIR, INSTANCE_DIR, Config, TestConfig

__all__ = ["Config", "TestConfig", "BASE_DIR", "INSTANCE_DIR"]