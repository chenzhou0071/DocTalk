@echo off
chcp 65001 >nul
echo ========================================
echo AI 对话与知识库系统 - 环境安装
echo ========================================
echo.

:: 检查管理员权限
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [警告] 建议以管理员身份运行此脚本
    echo.
    pause
)

:: 检查 Python
echo [1/4] 检查 Python 环境...
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [错误] 未检测到 Python！
    echo 请先安装 Python 3.11 或更高版本
    echo 下载地址: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
) else (
    python --version
    echo [✓] Python 已安装
)
echo.

:: 检查 Node.js
echo [2/4] 检查 Node.js 环境...
node --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [错误] 未检测到 Node.js！
    echo 请先安装 Node.js 18 或更高版本
    echo 下载地址: https://nodejs.org/
    echo.
    pause
    exit /b 1
) else (
    node --version
    npm --version
    echo [✓] Node.js 已安装
)
echo.

:: 安装后端依赖
echo [3/4] 安装后端依赖...
cd back-end
if not exist ".env" (
    echo [提示] 正在创建 .env 配置文件...
    copy .env.example .env >nul
    echo [!] 请编辑 back-end\.env 文件，填入你的 API Keys
    echo.
)

echo 正在安装 Python 依赖包...
pip install -r requirements.txt
if %errorLevel% neq 0 (
    echo [错误] Python 依赖安装失败！
    echo 请检查网络连接或尝试使用国内镜像：
    echo pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    cd ..
    pause
    exit /b 1
)
echo [✓] 后端依赖安装完成
cd ..
echo.

:: 安装前端依赖
echo [4/4] 安装前端依赖...
cd front-end
echo 正在安装 Node.js 依赖包...
call npm install
if %errorLevel% neq 0 (
    echo [错误] Node.js 依赖安装失败！
    echo 请检查网络连接或尝试使用淘宝镜像：
    echo npm config set registry https://registry.npmmirror.com
    echo npm install
    cd ..
    pause
    exit /b 1
)
echo [✓] 前端依赖安装完成
cd ..
echo.

:: 完成
echo ========================================
echo 环境安装完成！
echo ========================================
echo.
echo 下一步：
echo 1. 编辑 back-end\.env 文件，填入你的 API Keys
echo    - DEEPSEEK_API_KEY (DeepSeek API)
echo    - DASHSCOPE_API_KEY (阿里云 DashScope API)
echo.
echo 2. 运行 start.bat 启动项目
echo.
echo 详细配置说明请查看: docs\环境配置说明.md
echo.
pause
