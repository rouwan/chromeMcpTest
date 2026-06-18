@echo off
taskkill //F //IM chrome.exe 2>nul
ping -n 2 127.0.0.1 >nul
del /F /Q "C:\Users\Administrator\.chrome-debug-profile\SingletonLock" 2>nul
del /F /Q "C:\Users\Administrator\.chrome-debug-profile\SingletonSocket" 2>nul
del /F /Q "C:\Users\Administrator\.chrome-debug-profile\SingletonCookie" 2>nul
start "" "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9223 --user-data-dir="C:\Users\Administrator\.chrome-debug-profile" --profile-directory="Profile 11"
