# Design Document

## Overview

The admin login functionality is already fully implemented in the banking application. The issue is that users are getting 404 errors when trying to access http://127.0.0.1:3000/admin-login. This design focuses on ensuring the existing admin login is accessible and providing clear guidance to users.

## Architecture

The application has two main server configurations:
1. **Main Server** (backend/app/main.py): Full FastAPI application with admin routes
2. **Simple Server** (main.py + routes.py): Static file server that may or may not include admin routes

## Components and Interfaces

### Existing Components
- **Admin Login Page**: `templates/admin-login.html` - Complete login form with styling
- **Admin API**: `backend/app/api/admin.py` - Authentication endpoint `/api/admin/login`
- **Admin Routes**: Defined in both `routes.py` and `backend/app/main.py`
- **Admin Dashboard**: `templates/admin-dashboard.html` - Post-login interface

### Server Routing
- Main server typically runs on port 8000 (configurable in config.py)
- Simple server may run on port 3000
- Both servers should serve admin routes consistently

## Data Models

No new data models needed. Existing admin authentication uses:
- Hardcoded credentials: username="admin", password="admin123"
- Session token stored in localStorage
- Admin user object with role information

## Error Handling

- 404 errors indicate wrong server/port access
- Connection errors suggest API server not running
- Authentication errors handled by existing error display

## Testing Strategy

**Unit Tests:**
- Verify admin routes exist on both server configurations
- Test admin login page loads correctly
- Validate API endpoint accessibility

**Integration Tests:**
- Test complete admin login flow
- Verify redirection to admin dashboard
- Test session management functionality