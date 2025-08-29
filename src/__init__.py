"""
Market Intelligence System - Qode Advisors LLP Technical Assignment

A comprehensive system for collecting, processing, and analyzing real-time market intelligence
from Twitter/X for Indian stock market discussions.
"""

__version__ = "1.0.0"
__author__ = "Qode Advisors LLP Technical Assignment"
__description__ = "Market Intelligence Data Collection & Analysis System"

# Conditional imports to avoid dependency issues during testing
try:
    from . import collectors
except ImportError:
    collectors = None

try:
    from . import processors
except ImportError:
    processors = None

try:
    from . import analyzers
except ImportError:
    analyzers = None

try:
    from . import storage
except ImportError:
    storage = None

try:
    from . import utils
except ImportError:
    utils = None

__all__ = [
    "collectors",
    "processors", 
    "analyzers",
    "storage",
    "utils"
] 