import logging
import os
from typing import Optional

def setup_logger(name: str, level: int = logging.INFO, log_file: Optional[str] = None, mode:str = 'a') -> logging.Logger:
    """
    Set up a logger with the specified name, level and log file info.
    Args:
        name (str): The name of the logger.
        level (int, optional): The logging level. Defaults to logging.INFO.
        log_file (str, optional): The file path to log messages to. If None, logs will not be written to a file.
    Returns:
        logging.Logger: Configured logger instance.
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Create a console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)

    # Create a formatter and set it for the handler
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)

    # Add the handler to the logger
    if not any(isinstance(h, logging.StreamHandler) for h in logger.handlers):
        logger.addHandler(console_handler)

    # Optionally add a file handler
    if log_file:
        # Ensure the directory exists
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        try:
            # Check if a file handler already exists
            if not any(isinstance(h, logging.FileHandler) for h in logger.handlers):
                file_handler = logging.FileHandler(log_file, mode= mode)
                file_handler.setLevel(logging.WARNING)
                file_handler.setFormatter(formatter)
                logger.addHandler(file_handler)
        except Exception as e:
            logger.error(f"Failed to create file handler for {log_file}: {e}")

    return logger