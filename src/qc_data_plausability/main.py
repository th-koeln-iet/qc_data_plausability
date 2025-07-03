import logging
from src.qc_data_plausability.config import CONFIG
from src.qc_data_plausability.catalog import build_catalog
from src.qc_data_plausability.checks import run_checks

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)


def main(catalog=True, checks=True):
    if catalog:
        logging.getLogger(__name__).info("Starting pipeline")
        catalog = build_catalog(CONFIG)
        logging.getLogger(__name__).info(f"Catalog contains {len(catalog)} records")
    if checks:
        run_checks(CONFIG)


if __name__ == '__main__':
    main(True, True)
