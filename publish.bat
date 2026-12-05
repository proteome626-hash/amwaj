@echo off
echo Exporting latest WordPress site from http://amwaj.local ...
python "%~dp0export_static.py"
if errorlevel 1 (
  echo Export failed! Make sure LocalWP amwaj site is running.
  pause
  exit /b 1
)
cd /d "%~dp0"
git add -A
git commit -m "Update Amwaj website"
git push
echo Done! Your live GitHub Pages site will update within 1-2 minutes.
pause
