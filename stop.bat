@echo off
chcp 65001 >nul
echo ========================================
echo AI 对话与知识库系统 - 停止服务
echo ========================================
echo.

echo 正在停止服务...
echo.

:: 停止 Python 进程（后端）
echo [1/2] 停止后端服务...
taskkill /F /FI "WINDOWTITLE eq AI Chat - 后端服务*" >nul 2>&1
if %errorLevel% equ 0 (
    echo [✓] 后端服务已停止
) else (
    echo [!] 未找到运行中的后端服务
)
echo.

:: 停止 Node.js 进程（前端）
echo [2/2] 停止前端服务...
taskkill /F /FI "WINDOWTITLE eq AI Chat - 前端服务*" >nul 2>&1
if %errorLevel% equ 0 (
    echo [✓] 前端服务已停止
) else (
    echo [!] 未找到运行中的前端服务
)
echo.

echo ========================================
echo 服务已停止
echo ========================================
echo.
pause
