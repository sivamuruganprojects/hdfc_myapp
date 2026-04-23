"""
URL parsing utilities for semicolon-separated parameters
"""
from typing import Dict, Optional
import re
from urllib.parse import unquote


def parse_semicolon_params(url_path: str) -> Dict[str, str]:
    """
    Parse semicolon-separated parameters from URL path.
    
    Handles URLs like:
    - /retail-app/my-accounts/download-statements;selectedAccount=account_id
    - /path;param1=value1;param2=value2
    
    Args:
        url_path: The URL path containing semicolon-separated parameters
        
    Returns:
        Dictionary of parameter key-value pairs
    """
    params = {}
    
    try:
        # Split by semicolon to get parameter parts
        if ';' in url_path:
            # Get everything after the first semicolon
            param_string = url_path.split(';', 1)[1]
            
            # Split by semicolons to get individual parameters
            param_parts = param_string.split(';')
            
            for part in param_parts:
                if '=' in part:
                    key, value = part.split('=', 1)
                    # URL decode the key and value
                    key = unquote(key.strip())
                    value = unquote(value.strip())
                    params[key] = value
                    
    except Exception as e:
        # Log error but return empty dict for graceful fallback
        print(f"Warning: Failed to parse semicolon parameters from '{url_path}': {e}")
        
    return params


def validate_account_id_format(account_id: str) -> bool:
    """
    Validate account ID format.
    
    Args:
        account_id: The account ID to validate
        
    Returns:
        True if format is valid, False otherwise
    """
    if not account_id:
        return False
        
    # Check for UUID format (8-4-4-4-12 characters)
    uuid_pattern = r'^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$'
    
    return bool(re.match(uuid_pattern, account_id.lower()))


def extract_account_from_url(url_path: str) -> Optional[str]:
    """
    Extract and validate account ID from semicolon-separated URL.
    
    Args:
        url_path: The URL path to extract account ID from
        
    Returns:
        Valid account ID if found and valid, None otherwise
    """
    params = parse_semicolon_params(url_path)
    account_id = params.get('selectedAccount')
    
    if account_id and validate_account_id_format(account_id):
        return account_id
        
    return None


def log_request_error(error_type: str, url_path: str, error_message: str) -> None:
    """
    Log request errors with consistent formatting.
    
    Args:
        error_type: Type of error (e.g., "URL_PARSING", "VALIDATION")
        url_path: The URL path that caused the error
        error_message: Detailed error message
    """
    import datetime
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {error_type} ERROR - URL: {url_path} - {error_message}")


def create_error_response(error_code: str, user_message: str, technical_details: str = None) -> dict:
    """
    Create consistent error response format.
    
    Args:
        error_code: Short error code for categorization
        user_message: User-friendly error message
        technical_details: Technical details for debugging (optional)
        
    Returns:
        Standardized error response dictionary
    """
    response = {
        "error": user_message,
        "code": error_code
    }
    
    if technical_details:
        response["details"] = technical_details
        
    return response