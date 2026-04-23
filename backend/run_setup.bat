@echo off
REM Run database setup inside Docker container (Windows)

echo Running database setup in Docker container...
docker exec -it hdfc_backend python setup_database.py

echo.
echo Verifying database...
docker exec -it hdfc_backend python verify_database.py

echo.
echo Done! Press any key to exit...
pause
