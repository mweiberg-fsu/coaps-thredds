from imports import *
from utils import setup_logger, save_to_csv
import re
from datetime import datetime

# Set up logger for data_eval
logger = setup_logger('data_eval', os.path.join(os.getcwd(), 'logs'))

def evaluate_nc_file(data_dir, vessel, year, month, day, output_csv_dir):
    """
    Evaluate NetCDF file(s) for the specified vessel and date, or the newest file if no match is found.
    Save metadata to CSV and log details.
    
    :param data_dir: Base directory where NetCDF files are stored (e.g., 'input/data').
    :param vessel: Specific vessel (e.g., 'KAOU').
    :param year: Specific year (e.g., '2011').
    :param month: Specific month (e.g., '06' for June).
    :param day: Specific day (e.g., '13' for 13th).
    :param output_csv_dir: Directory to save the metadata CSV (e.g., 'output/csv').
    :return: None
    """
    logger.info(f"Starting evaluation of NetCDF file(s) for {vessel}/{year}-{month}-{day}")
    
    # Construct the path to the NetCDF files
    nc_dir = os.path.join(data_dir, vessel, year)
    if not os.path.exists(nc_dir):
        logger.error(f"Directory {nc_dir} does not exist")
        return
    
    # Find all .nc files
    nc_files = [f for f in os.listdir(nc_dir) if f.endswith('.nc')]
    if not nc_files:
        logger.error(f"No .nc files found in {nc_dir}")
        return
    
    # Try to find files matching the specific date
    date_pattern = f"{vessel}_{year}{month}{day}"
    matching_files = [f for f in nc_files if f.startswith(date_pattern)]
    
    if matching_files:
        # Evaluate all matching files for the specific date
        selected_files = sorted(matching_files)
        logger.info(f"Found {len(selected_files)} file(s) for {vessel}/{year}-{month}-{day}: {selected_files}")
    else:
        # If no match, find the newest file by parsing dates
        logger.warning(f"No .nc files found for {vessel}/{year}-{month}-{day}, selecting newest file")
        date_regex = re.compile(r'{}_(\d{{8}})(v\d+)?\.nc'.format(vessel))
        file_dates = []
        for f in nc_files:
            match = date_regex.match(f)
            if match:
                date_str = match.group(1)  # YYYYMMDD
                try:
                    file_date = datetime.strptime(date_str, '%Y%m%d')
                    file_dates.append((f, file_date))
                except ValueError:
                    logger.warning(f"Could not parse date from filename: {f}")
                    continue
        if not file_dates:
            logger.error(f"No valid .nc files with parseable dates found in {nc_dir}")
            return
        # Select the newest file
        selected_files = [max(file_dates, key=lambda x: x[1])[0]]
        logger.info(f"Selected newest file: {selected_files[0]}")
    
    # Evaluate each selected file
    for nc_file in selected_files:
        nc_path = os.path.join(nc_dir, nc_file)
        logger.info(f"Evaluating NetCDF file: {nc_path}")
        
        try:
            # Open the NetCDF file
            with netCDF4.Dataset(nc_path, 'r') as nc:
                # Extract variable metadata
                variables = []
                for var_name in nc.variables:
                    var = nc.variables[var_name]
                    # Get attributes as a list of key-value pairs
                    attributes = [f"{attr}: {var.getncattr(attr)}" for attr in var.ncattrs()]
                    var_info = {
                        'Variable': var_name,
                        'Dimensions': ', '.join(var.dimensions),
                        'DataType': str(var.dtype),
                        'Shape': str(var.shape),
                        'Attributes': ', '.join(attributes)
                    }
                    variables.append(var_info)
                
                # Log detailed metadata
                logger.debug(f"Variables in {nc_file}: {list(nc.variables.keys())}")
                for var_info in variables:
                    logger.debug(f"Metadata for {var_info['Variable']}: Dimensions={var_info['Dimensions']}, "
                                f"DataType={var_info['DataType']}, Shape={var_info['Shape']}, "
                                f"Attributes={var_info['Attributes']}")
                
                # Create DataFrame from variable metadata
                df = pd.DataFrame(variables)
                
                # Save to CSV
                csv_filename = f"{nc_file.replace('.nc', '')}.csv"
                save_to_csv(df, output_csv_dir, csv_filename)
                logger.info(f"Saved metadata to {os.path.join(output_csv_dir, csv_filename)}")
        
        except Exception as e:
            logger.error(f"Error evaluating {nc_path}: {str(e)}")
            continue
        
        logger.info(f"Completed evaluation of {nc_file}")
    
    logger.info(f"Finished evaluation for {vessel}/{year}-{month}-{day}")