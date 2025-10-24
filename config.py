# Configuration file for THREDDS server connection and data processing
BASE_URL = 'https://tds.coaps.fsu.edu/thredds/catalog/samos/data/'
DATA_TYPE = 'intermediate'  # Options: 'preliminary', 'intermediate', 'research'
VESSEL = 'WDC9417'  # Specific vessel to explore (reverted to KAOU; change to WDC9417 if valid)
YEAR = '2025'  # Specific year to explore (reverted to 2011; change to 2025 if valid)
MONTH = '06'   # Specific month to explore (e.g., '06' for June)
DAY = '13'     # Specific day to explore (e.g., '13' for 13th)
CSV_DIR = 'input/csv'  # Base directory for catalog CSV files
DATA_DIR = 'input/data'  # Base directory for NetCDF files
OUTPUT_CSV_DIR = 'output/csv'  # Base directory for output CSV files (NetCDF metadata)
LOGS_DIR = 'logs'  # Directory for log files