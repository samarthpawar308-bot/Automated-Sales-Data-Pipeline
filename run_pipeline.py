import subprocess
import sys
import logging
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_DIR / "pipeline.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

PIPELINE_STEPS = [
    "data_cleaning.py",
    "data_validation.py",
    "business_transformation.py",
    "load_payments.py",
    "load_products.py",
    "load_product_data.py",
    "load_to_mysql.py"
]


def run_step(script_name):
    script_path = SRC_DIR / script_name

    logger.info("Starting step: %s", script_name)

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=BASE_DIR,
        check=False
    )

    if result.returncode != 0:
        logger.error(
            "Step failed: %s | Exit code: %s",
            script_name,
            result.returncode
        )
        raise RuntimeError(f"Pipeline failed at {script_name}")

    logger.info("Completed step: %s", script_name)

def main():
    start_time = datetime.now()

    logger.info("Starting Olist ETL Pipeline")

    try:
        for step in PIPELINE_STEPS:
            run_step(step)

        duration = datetime.now() - start_time

        logger.info(
            "Pipeline completed successfully in %s",
            duration
        )

    except Exception:
        logger.exception("Pipeline failed")
        sys.exit(1)
