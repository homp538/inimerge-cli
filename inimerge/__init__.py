'''Layered INI merger.'''

from .core import IniParseError, merge_documents, parse_ini, render_ini

__all__ = ['IniParseError', 'merge_documents', 'parse_ini', 'render_ini']
__version__ = '0.1.0'
