from importlib.metadata import version

from debt_api.log_config import setup_logging

__version__ = version("debt-api")

setup_logging()
