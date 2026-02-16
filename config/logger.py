"""
Logging Configuration
Centralized logging setup for the application
"""

import logging
import logging.handlers
import os
from pathlib import Path


class LoggerSetup:
    """Logger configuration and setup"""
    
    @staticmethod
    def setup_logger(
        name="franking_app",
        log_file=None,
        level=logging.INFO,
        log_to_console=True,
        log_to_file=True,
        max_bytes=10*1024*1024,  # 10 MB
        backup_count=5
    ):
        """
        Setup application logger
        
        Args:
            name: Logger name
            log_file: Path to log file
            level: Logging level
            log_to_console: Enable console logging
            log_to_file: Enable file logging
            max_bytes: Max log file size before rotation
            backup_count: Number of backup files to keep
            
        Returns:
            Configured logger instance
        """
        # Create logger
        logger = logging.getLogger(name)
        logger.setLevel(level)
        
        # Clear existing handlers
        logger.handlers.clear()
        
        # Create formatter
        formatter = logging.Formatter(
            fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Console handler
        if log_to_console:
            console_handler = logging.StreamHandler()
            console_handler.setLevel(level)
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)
        
        # File handler with rotation
        if log_to_file and log_file:
            # Create log directory if it doesn't exist
            log_dir = Path(log_file).parent
            log_dir.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding='utf-8'
            )
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        
        return logger
    
    @staticmethod
    def get_logger(name=None):
        """
        Get existing logger or create new one
        
        Args:
            name: Logger name (default: root logger)
            
        Returns:
            Logger instance
        """
        if name:
            return logging.getLogger(name)
        return logging.getLogger()


# Application logger instance
app_logger = LoggerSetup.setup_logger(
    name="franking_app",
    log_file="logs/application.log",
    level=logging.INFO
)


# Convenience functions
def log_info(message):
    """Log info message"""
    app_logger.info(message)


def log_error(message, exc_info=False):
    """Log error message"""
    app_logger.error(message, exc_info=exc_info)


def log_warning(message):
    """Log warning message"""
    app_logger.warning(message)


def log_debug(message):
    """Log debug message"""
    app_logger.debug(message)


def log_critical(message):
    """Log critical message"""
    app_logger.critical(message)


# Example usage
if __name__ == "__main__":
    # Test logging
    log_info("Application started")
    log_debug("Debug message")
    log_warning("Warning message")
    log_error("Error message")
    log_critical("Critical message")
    
    try:
        1 / 0
    except Exception as e:
        log_error(f"Exception occurred: {e}", exc_info=True)
