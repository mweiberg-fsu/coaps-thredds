from imports import *
from utils import setup_logger
from data_exp import get_data_type_catalog, get_vessel_catalog, get_year_catalog, list_files

# Set up logger for data_get
logger = setup_logger('data_get', os.path.join(os.getcwd(), 'logs'))

def download_files(base_url, data_type, vessel, year, data_dir):
    """
    Download NetCDF files for the specified vessel and year from the THREDDS server, 
    skipping files that already exist locally.
    
    :param base_url: Base URL of the THREDDS server catalog.
    :param data_type: Type of data ('preliminary', 'intermediate', or 'research').
    :param vessel: Specific vessel to download files for (e.g., 'KAOU').
    :param year: Specific year to download files for (e.g., '2011').
    :param data_dir: Base directory to save NetCDF files.
    :return: None
    """
    logger.info(f"Starting download for {vessel}/{year}")
    
    # Get the catalog for the data type
    cat = get_data_type_catalog(base_url, data_type)
    if not cat:
        logger.error("No catalog found or error occurred. Exiting.")
        return
    
    # Get the vessel catalog
    vessel_cat = get_vessel_catalog(cat, vessel)
    if not vessel_cat:
        logger.error(f"Could not access vessel catalog for {vessel}. Exiting.")
        return
    
    # Get the year catalog
    year_cat = get_year_catalog(vessel_cat, year)
    if not year_cat:
        logger.error(f"Could not access year catalog for {year}. Exiting.")
        return
    
    # List files in the year
    files = list_files(year_cat)
    if not files:
        logger.error(f"No files found for {vessel}/{year} or error occurred. Exiting.")
        return
    
    # Create directory for the files
    download_dir = os.path.join(data_dir, vessel, year)
    os.makedirs(download_dir, exist_ok=True)
    logger.info(f"Created download directory: {download_dir}")
    
    # Download each file if it doesn't already exist
    base_download_url = base_url.replace('/catalog/', '/fileServer/') + f"{data_type}/{vessel}/{year}/"
    for file in files:
        if file.endswith('.nc'):
            file_path = os.path.join(download_dir, file)
            if os.path.exists(file_path):
                logger.info(f"File {file} already exists at {file_path}, skipping download")
                continue
            
            download_url = base_download_url + file
            logger.info(f"Downloading {file} from {download_url}")
            try:
                response = requests.get(download_url, stream=True)
                if response.status_code == 200:
                    with open(file_path, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)
                    logger.info(f"Successfully downloaded {file} to {file_path}")
                else:
                    logger.error(f"Failed to download {file}: Status code {response.status_code}")
            except Exception as e:
                logger.error(f"Error downloading {file}: {str(e)}")
        else:
            logger.warning(f"Skipping non-NetCDF file: {file}")
    
    logger.info(f"Download completed for {vessel}/{year}")