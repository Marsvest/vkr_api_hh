import logging


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(filename="api.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

logger_config: logging.Logger = logging.getLogger(name=__name__)
