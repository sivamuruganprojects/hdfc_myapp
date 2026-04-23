"""
FastAPI Main Application - Serves HTML and API
"""
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import httpx

from app.database import Base, engine
from app import models
from app.utils.url_parser import extract_account_from_url

app = FastAPI(title="HDFC Banking API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Create database tables (for defined ORM models)
Base.metadata.create_all(bind=engine)

# Serve HTML files
@app.get("/")
async def home():
    return FileResponse("static/home.html")


LOGIN_URL = (
    "/auth/realms/retail/protocol/openid-connect/auth"
    "?response_type=code&client_id=bb-web-client"
    "&state=bjVmYkpDb25sQkJjbDhJMTRnTllwbGk0U0xXYlVlckZucnp2Ty1TbEhFZGV-"
    "&redirect_uri=https%3A%2F%2Fnow.hdfc.bank.in%2Fretail-app%2Fselect-context"
    "&scope=openid"
    "&code_challenge=5L47KhQy_evCAO2Q31mmwX53KJDKWUX_uGNtgq9vA0E"
    "&code_challenge_method=S256"
    "&nonce=bjVmYkpDb25sQkJjbDhJMTRnTllwbGk0U0xXYlVlckZucnp2Ty1TbEhFZGV-"
)


@app.get("/login")
async def login():
    return FileResponse("static/login.html")


@app.get("/netbanking/")
async def netbanking():
    return FileResponse("static/login.html")


@app.get("/login2")
async def login2():
    return FileResponse("static/login2.html")


@app.get("/auth/realms/retail/protocol/openid-connect/auth")
async def openid_auth():
    return FileResponse("static/login2.html")


@app.get("/logged-out")
async def logged_out():
    return FileResponse("static/logged-out.html")


@app.get("/retail-app/logoutuser")
async def logoutuser():
    return FileResponse("static/logged-out.html")


@app.get("/debug")
async def debug_session():
    return FileResponse("static/debug_session.html")


@app.get("/test-storage")
async def test_storage():
    return FileResponse("static/test_storage.html")


@app.get("/test-session")
async def test_session():
    return FileResponse("static/test-session.html")


@app.get("/dashboard")
async def dashboard_redirect():
    return RedirectResponse(url="/retail-app/dashboard?refNo=e4c1528a9c7dbec0019c8a26a4477087", status_code=301)


@app.get("/retail-app/dashboard")
async def dashboard_page(refNo: str = None):
    if not refNo:
        return RedirectResponse(url="/retail-app/dashboard?refNo=e4c1528a9c7dbec0019c8a26a4477087", status_code=302)
    return FileResponse("static/dashboard.html")


@app.get("/statement")
async def statement_redirect():
    return RedirectResponse(url="/retail-app/my-accounts/download-statements;selectedAccount=faba9105-d4b4-4d3f-b59c-04231b752dc4", status_code=301)


@app.get("/retail-app/my-accounts/download-statements{params:path}")
async def statement_page_with_params(request: Request, params: str = ""):
    """
    Enhanced handler for HDFC-style statement download URLs with semicolon parameters.
    Handles URLs like: /retail-app/my-accounts/download-statements;selectedAccount=account_id
    """
    try:
        # Extract account ID from semicolon parameters in the URL
        url_path = str(request.url.path)
        account_id = extract_account_from_url(url_path)
        
        # Log the request for debugging
        print(f"Backend statement download request - URL: {url_path}")
        print(f"Captured params: {params}")
        if account_id:
            print(f"Extracted account ID: {account_id}")
        else:
            print("No valid account ID found in URL")
        
        # Always serve the account statement page
        return FileResponse("static/accountstatement.html")
        
    except Exception as e:
        print(f"Error serving statement page: {str(e)}")
        return FileResponse("static/accountstatement.html")

@app.get("/retail-app/my-accounts/download-statements")
async def statement_page_base(request: Request):
    """
    Handler for the base statement download URL without parameters.
    """
    try:
        # Log the request for debugging
        print(f"Backend statement download request (base) - URL: {request.url.path}")
        
        # Serve the account statement page
        return FileResponse("static/accountstatement.html")
        
    except Exception as e:
        print(f"Error serving statement page: {str(e)}")
        return FileResponse("static/accountstatement.html")


# Admin Panel Routes
@app.get("/admin-login")
async def admin_login_page():
    return FileResponse("static/admin-login.html")


@app.get("/admin-dashboard")
async def admin_dashboard_page():
    return FileResponse("static/admin-dashboard.html")


@app.get("/admin-users")
async def admin_users_page():
    return FileResponse("static/admin-users.html")


@app.get("/admin-accounts")
async def admin_accounts_page():
    return FileResponse("static/admin-accounts.html")


@app.get("/admin-beneficiaries")
async def admin_beneficiaries_page():
    return FileResponse("static/admin-beneficiaries.html")


@app.get("/admin-transfers")
async def admin_transfers_page():
    return FileResponse("static/admin-transfers.html")


@app.get("/admin-transactions")
async def admin_transactions_page():
    return FileResponse("static/admin-transactions.html")

@app.get("/{filename}")
async def serve_html(filename: str):
    file_path = Path(f"static/{filename}")
    if file_path.exists():
        return FileResponse(f"static/{filename}")
    return {"error": "File not found"}

# API routes will be added below
from app.api import auth, dashboard, accounts, transactions, admin

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(accounts.router, prefix="/api/accounts", tags=["accounts"])
app.include_router(transactions.router, prefix="/api/transactions", tags=["transactions"])
app.include_router(admin.router, prefix="/api", tags=["admin"])

# Include HTML serving routes - handled by frontend container
# import sys
# import os
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# from routes import router as html_router
# app.include_router(html_router)

# Proxy route for HDFC resources (images, CSS, JS)
@app.get("/auth/resources/{path:path}")
async def proxy_hdfc_resources(path: str):
    """
    Proxy requests to HDFC CDN for images and resources
    This allows the app to work when now.hdfc.bank.in is redirected to localhost
    """
    hdfc_url = f"https://www.hdfc.bank.in/auth/resources/{path}"
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(hdfc_url)
            
            # Return the proxied content with original headers
            return StreamingResponse(
                iter([response.content]),
                status_code=response.status_code,
                headers={
                    "Content-Type": response.headers.get("Content-Type", "application/octet-stream"),
                    "Cache-Control": "public, max-age=86400",  # Cache for 24 hours
                }
            )
    except Exception as e:
        # If proxy fails, return 404
        return {"error": f"Failed to proxy resource: {str(e)}"}, 404

@app.get("/content/dam/{path:path}")
async def proxy_hdfc_content(path: str):
    """
    Proxy requests to HDFC content CDN
    """
    hdfc_url = f"https://now.hdfc.bank.in/content/dam/{path}"
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(hdfc_url)
            
            return StreamingResponse(
                iter([response.content]),
                status_code=response.status_code,
                headers={
                    "Content-Type": response.headers.get("Content-Type", "application/octet-stream"),
                    "Cache-Control": "public, max-age=86400",
                }
            )
    except Exception as e:
        return {"error": f"Failed to proxy content: {str(e)}"}, 404

@app.get("/health")
async def health():
    return {"status": "healthy"}