"""
WSGI config for server project.
"""

import logging
import os

from _socket import gaierror
from django.core.wsgi import get_wsgi_application

logger = logging.getLogger(__name__)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.base")

application = get_wsgi_application()

# test if running in Docker
if os.environ.get("DB_HOST") is not None:
    logger.debug("initialising remote debug")
    host_debug_port = 45769
    try:
        import pydevd_pycharm

        pydevd_pycharm.settrace(
            "host.docker.internal",
            port=host_debug_port,
            stdoutToServer=True,
            stderrToServer=True,
            suspend=False,
        )
        logger.info(
            "pydevd_pycharm daemon attached to host debug port: %s", host_debug_port
        )
    except (ConnectionRefusedError, gaierror):
        logger.warning(
            "pydevd_pycharm daemon failed to connect to host debug port: %s - ignoring ...",
            host_debug_port,
        )
