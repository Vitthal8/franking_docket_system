"""
Configuration package for Franking Docket System
"""

from .database import Database
from .gst_rules import GSTRules

__all__ = ['Database', 'GSTRules']
