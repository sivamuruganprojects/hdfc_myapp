# Design Document: FastAPI Banking Frontend Application

## Overview

This design describes a FastAPI web application that serves a banking/financial interface using existing HTML templates and static assets. The application follows a simple architecture focused on static file serving and URL routing, with preparation for future PostgreSQL database integration.

The application uses FastAPI's built-in static file serving capabilities and route handlers to map URLs to HTML templates. All existing assets (HTML, CSS, JavaScript, images, fonts, SVG) are served from the template directory structure.

## Architecture

### High-Level Architecture

```
┌─────────────┐
│   Browser   │
└──────┬──────┘
       │ HTTP Requests
       ▼
┌─────────────────────────────────┐
│   FastAPI Application           │
│  ┌──────────────────────────┐  │
│  │  Route Handlers          │  │
│  │  - / → home.html         │  │
│  │  - /login → login.html   │  │
│  │  - /dashboard → ...      │  │
│  └──────────────────────────┘  │
│  ┌──────────────────────────┐  │
│  │  Static File Middleware  │  │
│  │  - /css/*                │  │
│  │  - /images/*             │  │
│  │  - /fonts/*              │  │
│  │  - /svg/*                │  │
│  │  - /assets/*             │  │
│  └──────────────────────────┘  │
└─────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────┐
│   Template Directory            │
│   - HTML files                  │
│   - CSS, JS, Images, Fonts, SVG │
└─────────────────────────────────┘
```

### Deployment Architecture

```
┌──────────────────────────────────┐
│   Docker Container               │
│  ┌────────────────────────────┐ │
│  │  FastAPI + Uvicorn         │ │
│  │  Port: 8000                │ │
│  └────────────────────────────┘ │
│  ┌────────────────────────────┐ │
│  │  Template Directory        │ │
│  │  (mounted volume)          │ │
│  └────────────────────────────┘ │
└──────────────────────────────────┘
       │
       ▼ (Future)
┌──────────────────────────────────┐
│   PostgreSQL Container           │
│   Port: 5432                     │
└──────────────────────────────────┘
```

## Components and Interfaces

### 1. Main Application Module (main.py)

The entry point for the FastAPI application.

**Responsibilities:**
- Initialize FastAPI application instance
- Configure static file mounting
- Register route handlers
- Configure CORS if needed
- Start uvicorn server

**Interface:**
```python
app = FastAPI(title="Banking Frontend Application")

# Static file mounts
app.mount("/css", StaticFiles(directory="template/css"), name="css")
app.mount("/images", StaticFiles(directory="template/images"), name="images")
app.mount("/fonts", StaticFiles(directory="template/fonts"), name="fonts")
app.mount("/svg", StaticFiles(directory="template/svg"), name="svg")
app.mount("/assets", StaticFiles(directory="template/assets"), name="assets")

# Route handlers return FileResponse or HTMLResponse
@app.get("/")
async def home() -> FileResponse

@app.get("/login")
async def login() -> FileResponse

# ... additional routes
```

### 2. Route Handlers Module (routes.py)

Contains all URL route definitions and their corresponding template mappings.

**Responsibilities:**
- Map URL paths to HTML template files
- Return appropriate HTTP responses
- Handle file not found errors

**Route Mappings:**
- `/` → `template/home.html`
- `/login` → `template/login.html`
- `/login2` → `template/login2.html`
- `/dashboard` → `template/dashboard1.html`
- `/statement` → `template/accountstatement.html`
- `/accounts` → `template/accounts.html`
- `/logout` → `template/logout.html`

**Interface:**
```python
from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter()

@router.get("/")
async def serve_home() -> FileResponse:
    return FileResponse("template/home.html")

@router.get("/login")
async def serve_login() -> FileResponse:
    return FileResponse("template/login.html")

# ... additional route handlers
```

### 3. Configuration Module (config.py)

Manages application configuration settings.

**Responsibilities:**
- Define application settings (host, port, debug mode)
- Define template directory paths
- Prepare database connection settings (for future use)

**Interface:**
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "Banking Frontend"
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    template_dir: str = "template"
    
    # Future database settings
    database_url: str = ""
    
    class Config:
        env_file = ".env"

settings = Settings()
```

### 4. Static File Serving

FastAPI's `StaticFiles` middleware handles serving static assets.

**Mounted Paths:**
- `/css` → `template/css/`
- `/images` → `template/images/`
- `/fonts` → `template/fonts/`
- `/svg` → `template/svg/`
- `/assets` → `template/assets/`

**MIME Type Handling:**
FastAPI automatically sets correct Content-Type headers based on file extensions:
- `.css` → `text/css`
- `.js` → `application/javascript`
- `.html` → `text/html`
- `.png`, `.jpg`, `.gif`, `.webp` → `image/*`
- `.woff`, `.woff2`, `.ttf`, `.eot` → `font/*`
- `.svg` → `image/svg+xml`

### 5. Docker Configuration

**Dockerfile:**
- Base image: `python:3.11-slim`
- Install FastAPI and uvicorn
- Copy application code and templates
- Expose port 8000
- Run uvicorn server

**docker-compose.yml:**
- Define FastAPI service
- Mount template directory as volume
- Expose port 8000
- Include PostgreSQL service (commented out for future use)

## Data Models

Currently, the application does not use data models as it only serves static content. Future database integration will require the following models:

### Future User Model (Placeholder)
```python
from pydantic import BaseModel

class User(BaseModel):
    id: int
    username: str
    email: str
    # Additional fields as needed
```

### Future Account Model (Placeholder)
```python
from pydantic import BaseModel
from decimal import Decimal

class Account(BaseModel):
    id: int
    user_id: int
    account_number: str
    balance: Decimal
    # Additional fields as needed
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Static Files Served with Correct MIME Types

*For any* static file in the template directory (CSS, JavaScript, images, fonts, SVG), when requested through the appropriate mounted path, the file should be served successfully with the correct Content-Type header matching its file extension.

**Validates: Requirements 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 7.1, 7.2, 7.4, 7.5, 7.6**

### Property 2: HTML Templates Served with Correct Content-Type

*For any* valid route that maps to an HTML template, when a user requests that route, the application should return the corresponding HTML file with Content-Type header set to "text/html" and HTTP status 200.

**Validates: Requirements 1.1, 7.3**

### Property 3: Non-Existent Routes Return 404

*For any* URL path that is not defined in the route handlers, when a user requests that path, the application should return HTTP status code 404.

**Validates: Requirements 8.1**

### Property 4: Missing Static Files Return 404

*For any* request to a static file path where the file does not exist, the application should return HTTP status code 404.

**Validates: Requirements 8.2**

### Property 5: Configurable Host and Port Binding

*For any* valid host and port configuration, when the application starts with those settings, it should successfully bind to the specified host and port and accept connections.

**Validates: Requirements 5.3**

### Property 6: Request Logging

*For any* incoming HTTP request, the application should create a log entry containing the request method, path, and timestamp.

**Validates: Requirements 5.4**

### Property 7: Error Logging

*For any* error that occurs during request processing, the application should create a log entry containing the error details and stack trace.

**Validates: Requirements 8.4**

## Error Handling

### HTTP Error Responses

The application handles errors using FastAPI's built-in exception handling:

1. **404 Not Found**: Returned when a route or static file doesn't exist
2. **500 Internal Server Error**: Returned when an unexpected error occurs during request processing
3. **405 Method Not Allowed**: Returned when a route is accessed with an unsupported HTTP method

### Error Logging Strategy

All errors are logged using Python's logging module:
- Request errors (4xx) logged at WARNING level
- Server errors (5xx) logged at ERROR level
- Include request details (method, path, headers) in error logs
- Include stack traces for debugging

### File Not Found Handling

When serving static files or templates:
- Check file existence before attempting to serve
- Return 404 with appropriate error message if file not found
- Log the missing file path for debugging

## Testing Strategy

### Dual Testing Approach

The application will use both unit tests and property-based tests for comprehensive coverage:

**Unit Tests** focus on:
- Specific route mappings (e.g., "/" returns home.html, "/login" returns login.html)
- Docker container startup and configuration
- Specific error scenarios
- Integration between components

**Property-Based Tests** focus on:
- Universal properties that hold for all static files
- MIME type correctness across all file types
- Error handling behavior across all invalid inputs
- Logging behavior across all requests

### Property-Based Testing Configuration

**Library**: Use `hypothesis` for Python property-based testing

**Configuration**:
- Minimum 100 iterations per property test
- Each test tagged with format: **Feature: fastapi-banking-frontend, Property {number}: {property_text}**
- Use custom generators for file paths, MIME types, and HTTP requests

**Test Organization**:
- `tests/unit/` - Unit tests for specific examples
- `tests/properties/` - Property-based tests for universal properties
- `tests/integration/` - Integration tests for Docker and end-to-end flows

### Example Property Test Structure

```python
from hypothesis import given, settings
import hypothesis.strategies as st

@settings(max_examples=100)
@given(file_path=st.sampled_from(list_css_files()))
def test_css_files_served_with_correct_mime_type(file_path):
    """
    Feature: fastapi-banking-frontend, Property 1: Static Files Served with Correct MIME Types
    """
    response = client.get(f"/css/{file_path}")
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/css"
```

### Unit Test Coverage

Unit tests should cover:
- All 7 specific route mappings (Requirements 2.1-2.7)
- Docker container starts successfully (Requirement 4.1)
- Port exposure works correctly (Requirement 4.2)
- Template directory is accessible (Requirement 4.3)
- Application starts automatically in container (Requirement 4.4)

### Integration Test Coverage

Integration tests should verify:
- Complete request/response cycle for each page
- Static assets load correctly when HTML pages are rendered
- Docker Compose setup works end-to-end
- Application can be accessed from outside the container

## Implementation Notes

### Directory Structure

```
.
├── main.py                 # FastAPI application entry point
├── routes.py              # Route handler definitions
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker image definition
├── docker-compose.yml    # Docker Compose configuration
├── .env                  # Environment variables
├── template/             # Static assets and HTML templates
│   ├── *.html           # HTML template files
│   ├── css/             # CSS files
│   ├── images/          # Image files
│   ├── fonts/           # Font files
│   ├── svg/             # SVG files
│   └── assets/          # Common assets
└── tests/               # Test files
    ├── unit/           # Unit tests
    ├── properties/     # Property-based tests
    └── integration/    # Integration tests
```

### Dependencies

**Core Dependencies**:
- `fastapi` - Web framework
- `uvicorn[standard]` - ASGI server
- `python-multipart` - For form data handling (future use)
- `pydantic-settings` - Configuration management

**Development Dependencies**:
- `pytest` - Testing framework
- `hypothesis` - Property-based testing
- `httpx` - HTTP client for testing
- `pytest-asyncio` - Async test support

### Future Database Integration

When PostgreSQL integration is added:
1. Add SQLAlchemy or similar ORM
2. Create database models in `models.py`
3. Add database connection in `database.py`
4. Update routes to fetch data from database
5. Add migration tool (Alembic)
6. Update Docker Compose to link services

The current architecture separates routing from business logic, making this integration straightforward.
