@echo off
:: MCP Chrome 调试浏览器 — 一键启动
:: 这个 Chrome 窗口与 MCP 通过端口 9222 通信，关闭后 MCP 无法操控
::
:: 用法：双击此文件，或在终端输入 "启动Chrome调试.bat"

set CHROME_PROFILE=%USERPROFILE%\.chrome-mcp-profile
if not exist "%CHROME_PROFILE%" mkdir "%CHROME_PROFILE%"

echo ================================
echo   MCP Chrome 调试浏览器
echo   调试端口: 9222
echo   用户目录: %CHROME_PROFILE%
echo ================================
echo.
echo Chrome 正在启动...
echo 请勿关闭此窗口，Chrome 会在前台运行。

start "" "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" ^
  --remote-debugging-port=9222 ^
  --user-data-dir="%CHROME_PROFILE%" ^
  "http://localhost:3000/"

echo Chrome 已启动。

ping -n 4 127.0.0.1 > nul
exit
