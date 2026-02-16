"""
Application Configuration
Central configuration file for the franking docket system
"""

import os
from pathlib import Path


class AppConfig:
    """Application configuration settings"""
    
    # Application Info
    APP_NAME = "India Post Franking Docket Management System"
    APP_VERSION = "1.0.0"
    APP_AUTHOR = "Franking Solutions"
    
    # Paths
    BASE_DIR = Path(__file__).parent.parent
    DATABASE_DIR = BASE_DIR / "database"
    REPORTS_DIR = BASE_DIR / "reports"
    BACKUPS_DIR = BASE_DIR / "backups"
    EXPORTS_DIR = BASE_DIR / "exports"
    
    # Database
    DATABASE_PATH = DATABASE_DIR / "franking.db"
    
    # UI Settings
    WINDOW_TITLE = APP_NAME
    WINDOW_WIDTH = 1400
    WINDOW_HEIGHT = 900
    THEME = "blue"
    APPEARANCE_MODE = "light"  # "light", "dark", or "system"
    
    # Business Settings
    DEFAULT_CURRENCY = "INR"
    CURRENCY_SYMBOL = "₹"
    
    # GST Settings
    GST_RATE = 18.00  # Percentage
    CGST_RATE = 9.00  # Half of GST
    SGST_RATE = 9.00  # Half of GST
    
    # Validation Settings
    MAX_FRANKING_DIFFERENCE = 1.00  # Maximum acceptable difference in rupees
    
    # Backup Settings
    AUTO_BACKUP_ENABLED = True
    BACKUP_RETENTION_DAYS = 30
    BACKUP_COUNT_LIMIT = 10
    
    # Export Settings
    EXPORT_DATE_FORMAT = "%Y-%m-%d"
    EXPORT_DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
    
    # PDF Settings
    PDF_PAGE_SIZE = "A4"
    PDF_AUTHOR = APP_AUTHOR
    PDF_TITLE_PREFIX = "Franking Docket"
    
    # Logging
    LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    LOG_FILE = BASE_DIR / "logs" / "application.log"
    LOG_MAX_SIZE = 10 * 1024 * 1024  # 10 MB
    LOG_BACKUP_COUNT = 5
    
    # Feature Flags
    ENABLE_AUTO_BACKUP = True
    ENABLE_DATA_EXPORT = True
    ENABLE_ADVANCED_REPORTS = True
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories if they don't exist"""
        directories = [
            cls.DATABASE_DIR,
            cls.REPORTS_DIR,
            cls.BACKUPS_DIR,
            cls.EXPORTS_DIR,
            cls.BASE_DIR / "logs"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_database_path(cls):
        """Get the database file path"""
        return str(cls.DATABASE_PATH)
    
    @classmethod
    def get_reports_dir(cls):
        """Get the reports directory path"""
        return str(cls.REPORTS_DIR)
    
    @classmethod
    def get_backups_dir(cls):
        """Get the backups directory path"""
        return str(cls.BACKUPS_DIR)
    
    @classmethod
    def get_exports_dir(cls):
        """Get the exports directory path"""
        return str(cls.EXPORTS_DIR)


# Initialize directories on import
AppConfig.create_directories()


# Environment-specific configurations
class DevelopmentConfig(AppConfig):
    """Development environment configuration"""
    DEBUG = True
    LOG_LEVEL = "DEBUG"


class ProductionConfig(AppConfig):
    """Production environment configuration"""
    DEBUG = False
    LOG_LEVEL = "INFO"
    ENABLE_AUTO_BACKUP = True


class TestingConfig(AppConfig):
    """Testing environment configuration"""
    DEBUG = True
    DATABASE_PATH = ":memory:"
    LOG_LEVEL = "DEBUG"


# Select configuration based on environment variable
ENV = os.getenv("FRANKING_ENV", "production").lower()

if ENV == "development":
    Config = DevelopmentConfig
elif ENV == "testing":
    Config = TestingConfig
else:
    Config = ProductionConfig
