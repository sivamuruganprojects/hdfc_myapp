# Banking Frontend Application

A FastAPI-based web application that serves a banking/financial interface with existing HTML templates and static assets.

## Features

- FastAPI backend serving HTML templates
- Admin panel with user management
- Static file serving (CSS, JavaScript, images, fonts, SVG)
- Docker containerization with PostgreSQL database
- Request logging and error handling
- API proxy for seamless frontend-backend communication

## Available Routes

### User Routes
- `/` - Home page
- `/login` - First login page
- `/login2` - Second login page (main user login)
- `/dashboard` - Dashboard page
- `/statement` - Account statement page
- `/accounts` - My accounts page
- `/logout` - Logout page

### Admin Routes
- `/admin-login` - Admin login page
- `/admin-dashboard` - Admin dashboard
- `/admin-users` - User management
- `/admin-accounts` - Account management
- `/admin-beneficiaries` - Beneficiary management
- `/admin-transfers` - Transfer management
- `/admin-transactions` - Transaction management

## Admin Access

### Quick Start
1. Start the application with Docker:
```bash
docker-compose up --build
```

2. Access admin panel at either:
   - **Frontend Server**: `http://localhost:3000/admin-login`
   - **Backend Server**: `http://localhost:8000/admin-login`

3. Login with default credentials:
   - **Username**: `admin`
   - **Password**: `admin123`

### Admin Panel Features
- **User Management**: Create, view, edit, and delete users
- **Account Management**: Manage bank accounts and balances
- **Transaction Monitoring**: View and manage all transactions
- **Beneficiary Management**: Handle beneficiary relationships
- **Transfer Operations**: Process and monitor transfers

### Troubleshooting Admin Access

#### 404 Error on Admin Login
If you get a 404 error when accessing `/admin-login`:

1. **Check which server you're using**:
   - Port 3000: Frontend server (with API proxy)
   - Port 8000: Backend server (direct API access)

2. **Verify containers are running**:
```bash
docker-compose ps
```

3. **Check container logs**:
```bash
docker-compose logs frontend
docker-compose logs backend
```

4. **Restart services if needed**:
```bash
docker-compose restart
```

#### API Connection Issues
If admin login page loads but authentication fails:

1. **Ensure backend container is running**:
```bash
docker-compose logs backend
```

2. **Check database connection**:
```bash
docker-compose logs db
```

3. **Verify network connectivity**:
```bash
docker network ls
docker network inspect myapp_banking-network
```

## Installation

### Docker Setup (Recommended)

1. **Clone and navigate to the project**:
```bash
git clone <repository-url>
cd banking-app
```

2. **Start all services**:
```bash
docker-compose up --build
```

3. **Access the application**:
   - **Frontend Server**: `http://localhost:3000` (recommended for users)
   - **Backend Server**: `http://localhost:8000` (direct API access)
   - **Admin Panel**: `http://localhost:3000/admin-login` or `http://localhost:8000/admin-login`

4. **Stop the application**:
```bash
docker-compose down
```

### Local Development

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Start PostgreSQL database**:
```bash
docker-compose up db -d
```

3. **Run frontend server**:
```bash
python main.py
```

4. **Run backend server** (in another terminal):
```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### First Time Setup

After starting the services:

1. **Verify database is running**:
```bash
docker-compose logs db
```

2. **Check if users exist**:
```bash
python backend/list_all_users.py
```

3. **Create sample data** (if needed):
```bash
python backend/create_dummy_users.py
python backend/create_sample_transactions.py
```

### Server Configuration

The application runs with two servers:

#### Frontend Server (Port 3000)
- **Purpose**: User interface and admin panel
- **Features**: 
  - Serves HTML templates from `/templates/`
  - Proxies API calls to backend server
  - Handles static file serving
- **Best for**: End users and admin access

#### Backend Server (Port 8000)  
- **Purpose**: API services and direct template serving
- **Features**:
  - Full REST API for all operations
  - Direct database access
  - Serves templates from `/static/`
- **Best for**: API development and testing

### Environment Variables

Configure in `.env` file:
```env
APP_NAME="Banking Frontend Application"
HOST=0.0.0.0
PORT=8000
DEBUG=True
STATIC_DIR=static
TEMPLATES_DIR=templates
DATABASE_URL=postgresql://postgres:postgres@db:5432/hdfc_banking
```

## Project Structure

```
.
├── main.py                 # FastAPI application entry point
├── routes.py              # Route handler definitions
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker image definition
├── docker-compose.yml    # Docker Compose configuration
├── .env                  # Environment variables
└── template/             # Static assets and HTML templates
    ├── *.html           # HTML template files
    ├── css/             # CSS files
    ├── images/          # Image files
    ├── fonts/           # Font files
    ├── svg/             # SVG files
    └── assets/          # Common assets
```

## Configuration

Edit `.env` file to configure:
- `APP_NAME` - Application name
- `HOST` - Server host (default: 0.0.0.0)
- `PORT` - Server port (default: 8000)
- `DEBUG` - Debug mode (default: True)
- `TEMPLATE_DIR` - Template directory path
- `DATABASE_URL` - Database connection (for future use)

## Testing

Run tests with pytest:
```bash
pytest
```

## Future Enhancements

- PostgreSQL database integration
- User authentication and authorization
- API endpoints for banking operations
- Database migrations with Alembic

## License

Proprietary
