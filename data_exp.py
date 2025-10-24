from imports import *
from utils import save_to_csv, setup_logger

# Set up logger for data_exp
logger = setup_logger('data_exp', os.path.join(os.getcwd(), 'logs'))

def get_data_type_catalog(base_url, data_type):
    """
    Retrieve the catalog for the specified data type.
    
    :param base_url: Base URL of the THREDDS server catalog.
    :param data_type: Type of data ('preliminary', 'intermediate', or 'research').
    :return: TDSCatalog object for the data type or None if failed.
    """
    catalog_url = f"{base_url}{data_type}/catalog.xml"
    try:
        response = requests.head(catalog_url)
        if response.status_code != 200:
            logger.error(f"Catalog URL {catalog_url} returned status code {response.status_code}")
            return None
        cat = TDSCatalog(catalog_url)
        logger.info(f"Successfully accessed catalog: {catalog_url}")
        return cat
    except Exception as e:
        logger.error(f"Error accessing catalog {catalog_url}: {str(e)}")
        return None

def list_vessels(cat):
    """
    List available vessels (subcatalogs) in the given catalog.
    
    :param cat: TDSCatalog object.
    :return: List of vessel names or empty list if failed.
    """
    if cat is None:
        logger.error("Catalog is None")
        return []
    try:
        if hasattr(cat, 'catalog_refs'):
            logger.debug(f"Type of catalog_refs: {type(cat.catalog_refs)}")
            logger.debug(f"Content of catalog_refs: {cat.catalog_refs}")
            if isinstance(cat.catalog_refs, dict):
                vessels = list(cat.catalog_refs.keys())
            else:
                vessels = [ref if isinstance(ref, str) else ref.name for ref in cat.catalog_refs]
            logger.info(f"Found vessels: {vessels}")
            return vessels
        else:
            logger.error("Catalog does not have catalog_refs attribute")
            return []
    except Exception as e:
        logger.error(f"Error listing vessels: {str(e)}")
        return []

def get_vessel_catalog(cat, vessel):
    """
    Retrieve the catalog for a specific vessel.
    
    :param cat: TDSCatalog object for the data type.
    :param vessel: Name of the vessel (e.g., 'KAOU').
    :return: TDSCatalog object for the vessel or None if failed.
    """
    if cat is None:
        logger.error("Catalog is None")
        return None
    try:
        if isinstance(cat.catalog_refs, dict):
            if vessel in cat.catalog_refs:
                return cat.catalog_refs[vessel].follow()
        else:
            for ref in cat.catalog_refs:
                ref_name = ref if isinstance(ref, str) else ref.name
                if ref_name == vessel:
                    return cat.catalog_refs[ref_name].follow() if isinstance(ref, str) else ref.follow()
        logger.error(f"Vessel '{vessel}' not found in catalog")
        return None
    except Exception as e:
        logger.error(f"Error accessing vessel catalog for {vessel}: {str(e)}")
        return None

def list_years(vessel_cat):
    """
    List available years (subcatalogs) for a vessel.
    
    :param vessel_cat: TDSCatalog object for the vessel.
    :return: List of year strings or empty list if failed.
    """
    if vessel_cat is None:
        logger.error("Vessel catalog is None")
        return []
    try:
        if hasattr(vessel_cat, 'catalog_refs'):
            logger.debug(f"Type of vessel catalog_refs: {type(vessel_cat.catalog_refs)}")
            logger.debug(f"Content of vessel catalog_refs: {vessel_cat.catalog_refs}")
            if isinstance(vessel_cat.catalog_refs, dict):
                years = list(vessel_cat.catalog_refs.keys())
            else:
                years = [ref if isinstance(ref, str) else ref.name for ref in vessel_cat.catalog_refs]
            logger.info(f"Found years: {years}")
            return years
        else:
            logger.error("Vessel catalog does not have catalog_refs attribute")
            return []
    except Exception as e:
        logger.error(f"Error listing years: {str(e)}")
        return []

def get_year_catalog(vessel_cat, year):
    """
    Retrieve the catalog for a specific year under a vessel.
    
    :param vessel_cat: TDSCatalog object for the vessel.
    :param year: Year as a string (e.g., '2011').
    :return: TDSCatalog object for the year or None if failed.
    """
    if vessel_cat is None:
        logger.error("Vessel catalog is None")
        return None
    try:
        if isinstance(vessel_cat.catalog_refs, dict):
            if year in vessel_cat.catalog_refs:
                return vessel_cat.catalog_refs[year].follow()
        else:
            for ref in vessel_cat.catalog_refs:
                ref_name = ref if isinstance(ref, str) else ref.name
                if ref_name == year:
                    return vessel_cat.catalog_refs[ref_name].follow() if isinstance(ref, str) else ref.follow()
        logger.error(f"Year '{year}' not found in vessel catalog")
        return None
    except Exception as e:
        logger.error(f"Error accessing year catalog for {year}: {str(e)}")
        return None

def list_files(year_cat):
    """
    List available dataset files in a year's catalog.
    
    :param year_cat: TDSCatalog object for the year.
    :return: List of dataset file names or empty list if failed.
    """
    if year_cat is None:
        logger.error("Year catalog is None")
        return []
    try:
        if hasattr(year_cat, 'datasets'):
            logger.debug(f"Type of datasets: {type(year_cat.datasets)}")
            logger.debug(f"Content of datasets: {year_cat.datasets}")
            if isinstance(year_cat.datasets, dict):
                files = list(year_cat.datasets.keys())
            else:
                files = [ds if isinstance(ds, str) else ds.name for ds in year_cat.datasets]
            logger.info(f"Found files: {files}")
            return files
        else:
            logger.error("Year catalog does not have datasets attribute")
            return []
    except Exception as e:
        logger.error(f"Error listing files: {str(e)}")
        return []

def explore_and_save_catalog(base_url, data_type, vessel, year, csv_dir):
    """
    Explore the THREDDS catalog and save results to separate CSV files.
    
    :param base_url: Base URL of the THREDDS server catalog.
    :param data_type: Type of data ('preliminary', 'intermediate', or 'research').
    :param vessel: Specific vessel to explore (e.g., 'KAOU').
    :param year: Specific year to explore (e.g., '2011').
    :param csv_dir: Base directory for CSV files.
    :return: None
    """
    logger.info("Starting catalog exploration")
    
    # Get the catalog for the data type
    cat = get_data_type_catalog(base_url, data_type)
    if not cat:
        logger.error("No catalog found or error occurred. Exiting.")
        return
    
    # List and save vessels
    vessels = list_vessels(cat)
    if vessels:
        vessels_df = pd.DataFrame(vessels, columns=['Vessel'])
        save_to_csv(vessels_df, csv_dir, 'ships.csv')
        logger.info(f"Vessels saved to {os.path.join(csv_dir, 'ships.csv')}")
    else:
        logger.error("No vessels found or error occurred. Exiting.")
        return
    
    # Create vessel-specific directory
    vessel_dir = os.path.join(csv_dir, vessel)
    
    # Explore the specified vessel
    vessel_cat = get_vessel_catalog(cat, vessel)
    if vessel_cat:
        # List and save years for the vessel
        years = list_years(vessel_cat)
        if years:
            years_df = pd.DataFrame(years, columns=['Year'])
            save_to_csv(years_df, vessel_dir, f"{vessel}_years.csv")
            logger.info(f"Years for {vessel} saved to {os.path.join(vessel_dir, f'{vessel}_years.csv')}")
            
            # Explore the specified year
            if year in years:
                year_cat = get_year_catalog(vessel_cat, year)
                if year_cat:
                    # List and save files in the year
                    files = list_files(year_cat)
                    if files:
                        files_df = pd.DataFrame(files, columns=['File'])
                        save_to_csv(files_df, vessel_dir, f"{vessel}_{year}.csv")
                        logger.info(f"Files for {vessel}/{year} saved to {os.path.join(vessel_dir, f'{vessel}_{year}.csv')}")
                    else:
                        logger.error(f"No files found for {vessel}/{year} or error occurred.")
                else:
                    logger.error(f"Could not access year catalog for {year}.")
            else:
                logger.error(f"Year '{year}' not found for {vessel}.")
        else:
            logger.error(f"No years found for {vessel} or error occurred.")
    else:
        logger.error(f"Could not access vessel catalog for {vessel}.")
    
    logger.info("Catalog exploration completed")