from imports import *
from config import BASE_URL, DATA_TYPE, VESSEL, YEAR, MONTH, DAY, CSV_DIR, DATA_DIR, OUTPUT_CSV_DIR, LOGS_DIR
from data_exp import explore_and_save_catalog
from data_get import download_files
from data_eval import evaluate_nc_file
from utils import setup_logger

# Set up logger for run
logger = setup_logger('run', LOGS_DIR)

# Run the catalog exploration, download files, and evaluate NetCDF file(s) for the specified date
if __name__ == "__main__":
    logger.info("Starting run.py")
    explore_and_save_catalog(BASE_URL, DATA_TYPE, VESSEL, YEAR, CSV_DIR)
    download_files(BASE_URL, DATA_TYPE, VESSEL, YEAR, DATA_DIR)
    evaluate_nc_file(DATA_DIR, VESSEL, YEAR, MONTH, DAY, OUTPUT_CSV_DIR)
    logger.info("Finished run.py")