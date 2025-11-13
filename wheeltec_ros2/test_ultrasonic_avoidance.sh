#!/bin/bash

echo "🎯 前后超声波雷达避障测试指南"
echo "================================"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_step() {
    echo -e "${BLUE}📋 步骤 $1: $2${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# 步骤1: 检查配置
print_step "1" "检查系统配置"
echo "检查配置文件..."
if [ -f ~/.wheeltec_ultrasonic_ports.json ]; then
    echo "当前配置:"
    cat ~/.wheeltec_ultrasonic_ports.json
    print_success "配置文件存在"
else
    print_warning "配置文件不存在，创建默认配置..."
    echo '{"front": "/dev/ttyCH343USB1", "back": "/dev/ttyCH343USB3"}' > ~/.wheeltec_ultrasonic_ports.json
fi

echo ""
echo "检查串口权限..."
ls -la /dev/ttyCH343USB1 /dev/ttyCH343USB3 2>/dev/null || print_error "串口设备不存在"

# 步骤2: 编译系统
print_step "2" "编译系统"
echo "开始编译..."
colcon build --packages-select wheeltec_ultrasonic
if [ $? -eq 0 ]; then
    print_success "编译成功"
    source install/setup.bash
else
    print_error "编译失败，请检查代码"
    exit 1
fi

# 步骤3: 测试选项
echo ""
print_step "3" "选择测试方式"
echo "请选择测试方式:"
echo "1) 完整避障测试（推荐）"
echo "2) 仅传感器数据测试"
echo "3) 手动控制测试"
echo "4) 自动化测试脚本"
echo "5) 查看帮助"

read -p "请输入选择 (1-5): " choice

case $choice in
    1)
        echo ""
        print_step "3.1" "启动完整避障系统"
        echo "即将启动避障系统，请确保:"
        echo "- 机器人放在安全的开阔区域"
        echo "- 准备好障碍物（纸板、书本等）"
        echo "- 准备好遥控器或键盘控制"
        echo ""
        read -p "按回车键继续..."
        
        echo "🚀 启动避障系统..."
        ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py
        ;;
    2)
        echo ""
        print_step "3.2" "传感器数据测试"
        echo "启动传感器节点..."
        ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py use_avoidance:=false &
        LAUNCH_PID=$!
        
        sleep 3
        echo ""
        echo "📊 观察传感器数据 (按Ctrl+C停止):"
        echo "前方传感器数据:"
        timeout 10 ros2 topic echo /ultrasonic/front --once
        echo ""
        echo "后方传感器数据:"
        timeout 10 ros2 topic echo /ultrasonic/back --once
        
        kill $LAUNCH_PID 2>/dev/null
        ;;
    3)
        echo ""
        print_step "3.3" "手动控制测试"
        echo "启动避障系统..."
        ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py &
        LAUNCH_PID=$!
        
        sleep 3
        echo ""
        echo "🎮 启动手动控制..."
        python3 src/wheeltec_ultrasonic/src/simple_move_test.py
        
        kill $LAUNCH_PID 2>/dev/null
        ;;
    4)
        echo ""
        print_step "3.4" "自动化测试"
        ./run_automated_test.sh
        ;;
    5)
        echo ""
        print_step "3.5" "测试帮助"
        cat << 'EOF'
🎯 避障测试详细说明:

📋 测试准备:
1. 确保USB1(前)和USB3(后)传感器连接正常
2. 检查串口权限: ls -la /dev/ttyCH343USB*
3. 准备障碍物: 纸板、书本、墙壁等

🧪 测试场景:

场景A - 前方避障:
1. 启动避障系统
2. 发送前进命令
3. 在前方放置障碍物
4. 观察: 机器人应该减速→停止→转向

场景B - 后方避障:
1. 发送后退命令  
2. 在后方放置障碍物
3. 观察: 机器人应该减速→停止→转向

场景C - 脱困测试:
1. 将机器人放在狭窄通道中
2. 前后都放置障碍物
3. 发送运动命令
4. 观察: 机器人应该原地旋转寻找出路

📊 观察指标:
- 传感器数据: ros2 topic echo /ultrasonic/front
- 避障输出: ros2 topic echo /cmd_vel_out  
- 系统状态: 查看终端日志

🔧 调试命令:
- 检查节点: ros2 node list
- 检查话题: ros2 topic list
- 实时监控: ros2 topic echo /ultrasonic/front /ultrasonic/back
EOF
        ;;
    *)
        print_error "无效选择"
        exit 1
        ;;
esac

