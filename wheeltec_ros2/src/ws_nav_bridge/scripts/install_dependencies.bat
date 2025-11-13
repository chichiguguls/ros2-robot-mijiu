@echo off
REM ============================================================================
REM WebSocket导航桥接节点 - Windows依赖安装脚本
REM ============================================================================

echo ==========================================
echo 安装 ws_nav_bridge 依赖项
echo ==========================================

REM 检查Python版本
echo.
echo 检查Python版本...
python --version

REM 安装websockets库
echo.
echo 安装 websockets 库...
pip install websockets

REM 检查是否安装成功
echo.
echo 验证安装...
python -c "import websockets; print('✅ websockets 版本:', websockets.__version__)"

echo.
echo ==========================================
echo ✅ 依赖安装完成！
echo ==========================================
echo.
echo 下一步：
echo 1. 编译包: colcon build --packages-select ws_nav_bridge
echo 2. call install\setup.bat
echo 3. 启动节点: ros2 launch ws_nav_bridge ws_nav_bridge.launch.py
echo.

pause

