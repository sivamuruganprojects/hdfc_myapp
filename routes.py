from fastapi import APIRouter, Request
from fastapi.responses import FileResponse, RedirectResponse
from typing import Dict, Optional
import re
from urllib.parse import unquote

router = APIRouter()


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


@router.get("/")
async def serve_home() -> FileResponse:
    return FileResponse("templates/home.html")


@router.get("/login")
async def serve_original_login() -> FileResponse:
    return FileResponse("templates/login.html")

@router.get("/mylogin")
async def serve_login() -> FileResponse:
    return FileResponse("templates/login.html")

@router.get("/login2")
async def serve_original_login2() -> FileResponse:
    return FileResponse("templates/login2.html")

@router.get("/login3")
async def serve_original_login2() -> FileResponse:
    return FileResponse("templates/login2.html")

@router.get("/auth/realms/retail/protocol/openid-connect/auth")
async def serve_real_auth() -> FileResponse:
    return FileResponse("templates/login2.html")

@router.get("/auth/realms/retail/protocol/openid-connect/auth/")
async def serve_real_auth_with_slash() -> FileResponse:
    return FileResponse("templates/login2.html")


@router.get("/real-auth/")
async def serve_real_auth_slash() -> FileResponse:
    """HDFC-style URL: https://now.hdfcbank.com/real-auth/"""
    return FileResponse("templates/login2.html")

# ── HDFC-Style URL Routes ─────────────────────────────────────────────────────
@router.get("/netbanking")
async def serve_netbanking_login() -> FileResponse:
    """HDFC-style URL: https://netbanking.hdfcbank.com/netbanking"""
    return FileResponse("templates/login.html")

@router.get("/netbanking/")
async def serve_netbanking_login_slash() -> FileResponse:
    """HDFC-style URL: https://netbanking.hdfcbank.com/netbanking/"""
    return FileResponse("templates/login.html")



# ── Additional HDFC-Style Routes for Post-Login Pages ────────────────────────
@router.get("/netbanking/dashboard")
async def serve_hdfc_dashboard() -> FileResponse:
    return FileResponse("templates/dashboard1.html")

@router.get("/retail-app/")
@router.get("/retail-app")
async def serve_retail_app_root() -> RedirectResponse:
    """Redirect /retail-app/ to the login page with OIDC parameters."""
    login_url = (
        "/retail-app/auth/realms/retail/protocol/openid-connect/auth/"
        "?cid="
        "&response_type=code"
        "&client_id=bb-web-client"
        "&state=elRjNXZHTVhtMVNZRjN6ZnFjZW90QXFMZUxXX2R1QkhweHdaSDA0YTNHeVlS"
        "&redirect_uri=elRjNXZHTVhtMVNZRjN6ZnFjZW90QXFMZUxXX2R1QkhweHdaSDA0YTNHeVlS"
    )
    return RedirectResponse(url=login_url, status_code=302)

@router.get("/retail-app/auth/realms/retail/protocol/openid-connect/auth/")
@router.get("/retail-app/auth/realms/retail/protocol/openid-connect/auth")
async def serve_retail_app_login() -> FileResponse:
    """Serve the login page for the OIDC auth URL under /retail-app/."""
    return FileResponse("templates/login2.html")

@router.get("/retail-app/dashboard")
async def serve_retail_dashboard() -> FileResponse:
    return FileResponse("templates/dashboard1.html")

@router.get("/netbanking/accounts")
async def serve_hdfc_accounts() -> FileResponse:
    return FileResponse("templates/accounts.html")

@router.get("/netbanking/statement")
async def serve_hdfc_statement() -> FileResponse:
    return FileResponse("templates/accountstatement.html")

@router.get("/retail-app/user-profile/personal")
async def serve_user_profile() -> FileResponse:
    return FileResponse("templates/user_profile.html")

@router.get("/retail-app/my-accounts/list")
async def serve_retail_accounts_list() -> FileResponse:
    return FileResponse("templates/accounts_list.html")

@router.get("/retail-app/my-accounts/download-statements{params:path}")
async def serve_retail_statements_with_params(request: Request, params: str = "") -> FileResponse:
    """
    Enhanced handler for HDFC-style statement download URLs.
    Handles semicolon-separated parameters like:
    /retail-app/my-accounts/download-statements;selectedAccount=account_id
    
    The {params:path} captures everything after the base URL including semicolons
    """
    try:
        # Get the full URL path for parameter extraction
        url_path = str(request.url.path)
        account_id = extract_account_from_url(url_path)
        
        # Log the request for debugging
        print(f"Statement download request - URL: {url_path}")
        print(f"Captured params: {params}")
        if account_id:
            print(f"Extracted account ID: {account_id}")
        else:
            print("No valid account ID found in URL")
        
        # Always serve the account statement page
        # The frontend JavaScript will handle the account parameter
        return FileResponse("templates/accountstatement.html")
        
    except Exception as e:
        print(f"Error serving statement page: {str(e)}")
        # Still serve the page but log the error
        return FileResponse("templates/accountstatement.html")

@router.get("/retail-app/my-accounts/download-statements")
async def serve_retail_statements_base(request: Request) -> FileResponse:
    """
    Handler for the base URL without parameters
    /retail-app/my-accounts/download-statements
    """
    try:
        # Log the request for debugging
        print(f"Statement download request (base) - URL: {request.url.path}")
        
        # Serve the account statement page
        return FileResponse("templates/accountstatement.html")
        
    except Exception as e:
        print(f"Error serving statement page: {str(e)}")
        # Still serve the page but log the error
        return FileResponse("templates/accountstatement.html")

@router.get("/retail-app/my-accounts/{rest:path}")
async def serve_my_accounts_catchall(request: Request, rest: str) -> FileResponse:
    """
    Catch-all for any /retail-app/my-accounts/* URL not matched above.
    Handles HDFC-style account details URLs containing '=' characters, e.g.:
    /retail-app/my-accounts/transactions-selectedAccount=<uuid>/details
    """
    path = str(request.url.path)
    if path.endswith("/details") or path.endswith("details"):
        return FileResponse("templates/account_details.html")
    # fallback — serve accounts list
    return FileResponse("templates/accounts_list.html")

@router.get("/logout")
async def serve_hdfc_logout() -> FileResponse:
    return FileResponse("templates/logout.html")


@router.get("/retail-app/logoutuser")
async def serve_retail_logout() -> FileResponse:
    return FileResponse("templates/logout.html")
# ── End HDFC-Style Routes ─────────────────────────────────────────────────────


@router.get("/dashboard")
async def serve_dashboard() -> FileResponse:
   return FileResponse("templates/dashboard1.html")

@router.get("/statement")
async def statement_redirect():
    return FileResponse("templates/accountstatement.html")

@router.get("/accounts")
async def serve_accounts() -> FileResponse:
    return FileResponse("templates/accounts.html")


# Admin Panel Routes
@router.get("/admin-login")
async def serve_admin_login() -> FileResponse:
    return FileResponse("templates/admin-login.html")


@router.get("/admin-dashboard")
async def serve_admin_dashboard() -> FileResponse:
    return FileResponse("templates/admin-dashboard.html")


@router.get("/admin-users")
async def serve_admin_users() -> FileResponse:
    return FileResponse("templates/admin-users.html")


@router.get("/admin-accounts")
async def serve_admin_accounts() -> FileResponse:
    return FileResponse("templates/admin-accounts.html")


@router.get("/admin-beneficiaries")
async def serve_admin_beneficiaries() -> FileResponse:
    return FileResponse("templates/admin-beneficiaries.html")


@router.get("/admin-transfers")
async def serve_admin_transfers() -> FileResponse:
    return FileResponse("templates/admin-transfers.html")


@router.get("/admin-transactions")
async def serve_admin_transactions() -> FileResponse:
    return FileResponse("templates/admin-transactions.html")
