@echo off
chcp 65001 >nul
echo ========================================
echo AI 对话与知识库系统 - 启动程序
echo ========================================
echo.

:: 检查 .env 文件
if not exist "back-end\.env" (
    echo [错误] 未找到配置文件！
    echo 请先运行 setup.bat 安装环境
    echo 并编辑 back-end\.env 文件配置 API Keys
    echo.
    pause
    exit /b 1
)

:: 检查依赖是否安装
if not exist "back-end\venv" (
    if not exist "back-end\__pycache__" (
        echo [警告] 后端依赖可能未安装
        echo 建议先运行 setup.bat 安装环境
        echo.
        pause
    )
)

if not exist "front-end\node_modules" (
    echo [错误] 前端依赖未安装！
    echo 请先运行 setup.bat 安装环境
    echo.
    pause
    exit /b 1
)

:: 启动后端
echo [1/2] 启动后端服务...
cd back-end
start "AI Chat - 后端服务" cmd /k "python main.py"
cd ..
echo [✓] 后端服务已启动
echo     地址: http://localhost:8000
echo     API 文档: http://localhost:8000/docs
echo.

:: 等待后端启动
echo 等待后端服务启动...
timeout /t 3 /nobreak >nul
echo.

:: 启动前端
echo [2/2] 启动前端服务...
cd front-end
start "AI Chat - 前端服务" cmd /k "npm run dev"
cd ..
echo [✓] 前端服务已启动
echo     地址: http://localhost:3000
echo.

:: 等待前端启动
echo 等待前端服务启动...
timeout /t 5 /nobreak >nul
echo.

:: 完成
echo ========================================
echo 启动完成！
echo ========================================
echo.
echo 服务地址:
echo   前端: http://localhost:3000
echo   后端: http://localhost:8000
echo   API 文档: http://localhost:8000/docs
echo.
echo 提示:
echo   - 两个服务窗口会保持打开状态
echo   - 关闭窗口即可停止服务
echo   - 按 Ctrl+C 可以停止单个服务
echo.
echo 正在打开浏览器...
timeout /t 2 /nobreak >nul

:: 打开浏览器
start http://localhost:3000

echo.
echo 如需帮助，请查看: docs\README.md
echo.
echo 按任意键关闭此窗口...
pause >nul
