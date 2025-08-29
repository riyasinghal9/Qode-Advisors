"""
Logging setup and configuration for the Market Intelligence System

Provides comprehensive logging with file rotation, colored console output,
and structured logging for production use.
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional

try:
    import colorlog
except ImportError:
    colorlog = None

from config import logging_config, LOGS_DIR

def setup_logging(log_level: str = "INFO", log_file: Optional[str] = None) -> None:
    """
    Setup comprehensive logging for the system
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional custom log file path
    """
    try:
        # Create logs directory if it doesn't exist
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        
        # Determine log file path
        if log_file is None:
            log_file = logging_config.LOG_FILE
        
        # Convert string log level to logging constant
        numeric_level = getattr(logging, log_level.upper(), logging.INFO)
        
        # Clear any existing handlers
        root_logger = logging.getLogger()
        for handler in root_logger.handlers[:]:
            root_logger.removeHandler(handler)
        
        # Create formatters
        detailed_formatter = logging.Formatter(
            logging_config.LOG_FORMAT
        )
        
        colored_formatter = colorlog.ColoredFormatter(
            "%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
            log_colors={
                'DEBUG': 'cyan',
                'INFO': 'green',
                'WARNING': 'yellow',
                'ERROR': 'red',
                'CRITICAL': 'red,bg_white',
            }
        )
        
        # Setup root logger
        root_logger.setLevel(numeric_level)
        
        # Console handler with colored output
        if logging_config.CONSOLE_LOGGING:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(numeric_level)
            
            if logging_config.COLORED_LOGS and colorlog:
                console_handler.setFormatter(colored_formatter)
            else:
                console_handler.setFormatter(detailed_formatter)
            
            root_logger.addHandler(console_handler)
        
        # File handler with rotation
        if log_file:
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=logging_config.MAX_LOG_SIZE_MB * 1024 * 1024,
                backupCount=logging_config.LOG_BACKUP_COUNT,
                encoding='utf-8'
            )
            file_handler.setLevel(numeric_level)
            file_handler.setFormatter(detailed_formatter)
            root_logger.addHandler(file_handler)
        
        # Error file handler (separate file for errors)
        error_log_file = LOGS_DIR / "errors.log"
        error_handler = logging.handlers.RotatingFileHandler(
            error_log_file,
            maxBytes=logging_config.MAX_LOG_SIZE_MB * 1024 * 1024,
            backupCount=logging_config.LOG_BACKUP_COUNT,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(detailed_formatter)
        root_logger.addHandler(error_handler)
        
        # Set specific logger levels
        logging.getLogger('selenium').setLevel(logging.WARNING)
        logging.getLogger('urllib3').setLevel(logging.WARNING)
        logging.getLogger('requests').setLevel(logging.WARNING)
        
        # Log successful setup
        logger = logging.getLogger(__name__)
        logger.info(f"Logging setup completed - Level: {log_level}, File: {log_file}")
        
    except Exception as e:
        # Fallback to basic logging if setup fails
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        logging.error(f"Failed to setup advanced logging: {e}")

def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the specified name
    
    Args:
        name: Logger name
        
    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)

def log_function_call(func):
    """
    Decorator to log function calls with parameters and execution time
    
    Args:
        func: Function to decorate
        
    Returns:
        Decorated function
    """
    def wrapper(*args, **kwargs):
        logger = logging.getLogger(func.__module__)
        
        # Log function call
        logger.debug(f"Calling {func.__name__} with args={args}, kwargs={kwargs}")
        
        try:
            # Execute function
            start_time = time.time()
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            # Log successful execution
            logger.debug(f"{func.__name__} completed in {execution_time:.4f}s")
            return result
            
        except Exception as e:
            # Log error
            logger.error(f"Error in {func.__name__}: {e}")
            raise
    
    return wrapper

def log_async_function_call(func):
    """
    Decorator to log async function calls with parameters and execution time
    
    Args:
        func: Async function to decorate
        
    Returns:
        Decorated async function
    """
    async def wrapper(*args, **kwargs):
        logger = logging.getLogger(func.__module__)
        
        # Log function call
        logger.debug(f"Calling async {func.__name__} with args={args}, kwargs={kwargs}")
        
        try:
            # Execute function
            start_time = time.time()
            result = await func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            # Log successful execution
            logger.debug(f"Async {func.__name__} completed in {execution_time:.4f}s")
            return result
            
        except Exception as e:
            # Log error
            logger.error(f"Error in async {func.__name__}: {e}")
            raise
    
    return wrapper

class PerformanceLogger:
    """
    Performance logging utility for tracking execution times and resource usage
    """
    
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"{name}.performance")
        self.start_time = None
        self.start_memory = None
    
    def __enter__(self):
        """Context manager entry"""
        self.start_time = time.time()
        # Note: Memory tracking would require psutil or similar
        self.logger.debug(f"Starting performance tracking for {self.name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        if self.start_time:
            execution_time = time.time() - self.start_time
            self.logger.info(f"{self.name} completed in {execution_time:.4f}s")
    
    def log_metric(self, metric_name: str, value: float, unit: str = ""):
        """Log a performance metric"""
        self.logger.info(f"Performance metric - {metric_name}: {value:.4f}{unit}")
    
    def log_slow_operation(self, operation_name: str, execution_time: float, threshold: float = 1.0):
        """Log slow operations that exceed the threshold"""
        if execution_time > threshold:
            self.logger.warning(f"Slow operation detected - {operation_name}: {execution_time:.4f}s (threshold: {threshold}s)")

# Import time for performance logging
import time 