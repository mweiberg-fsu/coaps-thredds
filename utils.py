from imports import *

def setup_logger(module_name, logs_dir):
    """
    Set up a logger for the specified module with a file handler.
    
    :param module_name: Name of the module (e.g., 'data_exp', 'run').
    :param logs_dir: Directory to save the log file.
    :return: Configured logger object.
    """
    # Ensure the logs directory exists
    os.makedirs(logs_dir, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger(module_name)
    logger.setLevel(logging.DEBUG)  # Capture all levels (DEBUG and above)
    
    # Avoid duplicate handlers if logger is reused
    if not logger.handlers:
        # Create file handler
        log_file = os.path.join(logs_dir, f"{module_name}.log")
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        
        # Create formatter
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(name)s - %(message)s')
        file_handler.setFormatter(formatter)
        
        # Add handler to logger
        logger.addHandler(file_handler)
    
    return logger

def save_to_csv(df, csv_dir, csv_filename):
    """
    Save a DataFrame to a CSV file in the specified directory.
    
    :param df: pandas DataFrame to save.
    :param csv_dir: Directory to save the CSV file.
    :param csv_filename: Name of the CSV file.
    :return: None
    """
    # Ensure the output directory exists
    os.makedirs(csv_dir, exist_ok=True)
    
    # Save the DataFrame to CSV
    output_path = os.path.join(csv_dir, csv_filename)
    df.to_csv(output_path, index=False)