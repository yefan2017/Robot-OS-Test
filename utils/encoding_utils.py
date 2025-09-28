# -*- coding: utf-8 -*-

import os
import locale
import logging

def get_system_encoding():
    """Get system encoding with fallback"""
    encoding = os.getenv('SYSTEM_ENCODING')
    if not encoding:
        try:
            encoding = locale.getpreferredencoding() or 'gbk'
        except Exception:
            encoding = 'gbk'
    logging.info(f"Using system encoding: {encoding}")
    return encoding

def safe_str(obj, encoding=None) -> str:
    """Safely convert object to string handling encoding issues"""
    if not encoding:
        encoding = get_system_encoding()
    
    try:
        return str(obj)
    except UnicodeEncodeError:
        try:
            return obj.encode(encoding, errors='replace').decode(encoding)
        except Exception as e:
            logging.warning(f"Encoding fallback failed: {e}")
            return repr(obj)
    except Exception as e:
        logging.error(f"String conversion error: {e}")
        return repr(obj)
