import logging
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from config import settings
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO if settings.debug else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(title=settings.app_name)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # Don't log requests for static resources to reduce noise
    static_extensions = ('.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.woff', '.woff2', '.ttf', '.eot')
    static_paths = ('/css/', '/js/', '/images/', '/fonts/', '/auth/resources/', '/content/dam/', '/static/')
    
    path = request.url.path.lower()
    is_static = (
        path.endswith(static_extensions) or 
        any(static_path in path for static_path in static_paths)
    )
    
    if not is_static:
        logger.info(f"Request: {request.method} {request.url.path}")
    
    response = await call_next(request)
    process_time = time.time() - start_time
    
    if not is_static:
        logger.info(f"Completed: {request.method} {request.url.path} - Status: {response.status_code} - Time: {process_time:.4f}s")
    
    return response

# Import and register routes FIRST (before static mounts)
from routes import router
app.include_router(router)

# API Proxy routes to backend server
import httpx
from fastapi.responses import JSONResponse

@app.api_route("/api/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_api(request: Request, path: str):
    """Proxy all API requests to the backend server"""
    backend_url = "http://backend:8000"
    target_url = f"{backend_url}/api/{path}"
    
    # Get request body if it exists
    body = None
    if request.method in ["POST", "PUT", "PATCH"]:
        body = await request.body()
    
    # Get query parameters
    query_params = str(request.url.query)
    if query_params:
        target_url += f"?{query_params}"
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(
                method=request.method,
                url=target_url,
                headers=dict(request.headers),
                content=body
            )
            
            # Return the response from backend
            return JSONResponse(
                content=response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text,
                status_code=response.status_code,
                headers=dict(response.headers)
            )
    except Exception as e:
        logger.error(f"API Proxy Error: {e}")
        return JSONResponse(
            content={"detail": f"Backend API unavailable: {str(e)}"},
            status_code=503
        )

# Mount static file directories AFTER routes
app.mount("/css", StaticFiles(directory="static/css"), name="css")
app.mount("/js", StaticFiles(directory="static/js"), name="js")
app.mount("/images", StaticFiles(directory="static/images"), name="images")
app.mount("/fonts", StaticFiles(directory="static/fonts"), name="fonts")
app.mount("/svg", StaticFiles(directory="static/svg"), name="svg")
app.mount("/assets", StaticFiles(directory="static/assets"), name="assets")

# Also mount under /static for compatibility
app.mount("/static", StaticFiles(directory="static"), name="static")

# Error handlers
from fastapi import HTTPException
from fastapi.responses import JSONResponse

@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    # Don't log 404s for static resources (CSS, JS, images, fonts, etc.)
    static_extensions = ('.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.woff', '.woff2', '.ttf', '.eot')
    static_paths = ('/css/', '/js/', '/images/', '/fonts/', '/auth/resources/', '/content/dam/')
    
    path = request.url.path.lower()
    is_static = (
        path.endswith(static_extensions) or 
        any(static_path in path for static_path in static_paths)
    )
    
    if not is_static:
        logger.warning(f"404 Not Found: {request.method} {request.url.path}")
    
    return JSONResponse(
        status_code=404,
        content={"detail": "The requested resource was not found"}
    )

@app.exception_handler(500)
async def internal_error_handler(request: Request, exc: Exception):
    logger.error(f"500 Internal Server Error: {request.method} {request.url.path}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
