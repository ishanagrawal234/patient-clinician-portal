@echo off
echo Starting Django Server using Virtual Environment...
call .\venv\Scripts\activate.bat
.\venv\Scripts\python.exe manage.py runserver
