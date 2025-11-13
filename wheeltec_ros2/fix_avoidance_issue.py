#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import subprocess
import time

def run_command(cmd):
    """运行命令并返回结果"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def diagnose_and_fix():
    print("🔧 避障问题诊断和修复")
    print("=" * 40)
    
    # 1. 检查节点是否运行
    print("1️⃣ 检查节点状态...")
    success, stdout, stderr = run_command("ros2 node list")
    if not success:
        print("❌ ROS2系统未运行，请先启动避障系统")
        return
    
    nodes = stdout.strip().split('\n')
    required_nodes = ['front_ultrasonic_node', 'back_ultrasonic_node', 'direction_based_avoidance_node']
    
    missing_nodes = []
    for node in required_nodes:
        if not any(node in n for n in nodes):
            missing_nodes.append(node)
    
    if missing_nodes:
        print(f"❌ 缺少节点: {missing_nodes}")
        print("请启动完整系统: ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py")
        return
    else:
        print("✅ 所有必需节点都在运行")
    
    # 2. 检查传感器数据
    print("\n2️⃣ 检查传感器数据...")
    for sensor in ['front', 'back']:
        print(f"  检查{sensor}传感器...")
        success, stdout, stderr = run_command(f"timeout 3 ros2 topic echo /ultrasonic/{sensor} --once")
        if success and 'range:' in stdout:
            # 提取距离值
            for line in stdout.split('\n'):
                if 'range:' in line:
                    try:
                        range_val = float(line.split(':')[1].strip())
                        print(f"    ✅ {sensor}传感器: {range_val:.3f}m")
                        break
                    except:
                        print(f"    ⚠️ {sensor}传感器数据格式异常")
        else:
            print(f"    ❌ {sensor}传感器无数据")
    
    # 3. 检查传感器激活状态
    print("\n3️⃣ 检查传感器激活状态...")
    for sensor in ['front', 'back']:
        success, stdout, stderr = run_command(f"timeout 2 ros2 topic echo /ultrasonic/{sensor}/active --once")
        if success and 'data:' in stdout:
            for line in stdout.split('\n'):
                if 'data:' in line:
                    active = 'true' in line.lower()
                    status = "激活" if active else "停止"
                    icon = "✅" if active else "❌"
                    print(f"    {icon} {sensor}传感器状态: {status}")
                    break
        else:
            print(f"    ⚠️ {sensor}传感器状态未知")
    
    # 4. 测试避障响应
    print("\n4️⃣ 测试避障响应...")
    print("  发送测试前进命令...")
    
    # 发送前进命令
    success, _, _ = run_command("ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.1}}' --once")
    if not success:
        print("    ❌ 无法发送测试命令")
        return
    
    time.sleep(0.5)  # 等待处理
    
    # 检查避障输出
    success, stdout, stderr = run_command("timeout 2 ros2 topic echo /cmd_vel_out --once")
    if success and stdout.strip():
        print("    ✅ 避障系统有响应")
        # 解析输出速度
        for line in stdout.split('\n'):
            if 'x:' in line and 'linear' in stdout:
                try:
                    vel = float(line.split(':')[1].strip())
                    print(f"    输出线速度: {vel:.3f} m/s")
                    if abs(vel) < 0.001:
                        print("    ⚠️ 输出速度为0，可能被避障系统阻止")
                    break
                except:
                    pass
    else:
        print("    ❌ 避障系统无响应")
        print("    这是主要问题！避障节点没有发布cmd_vel_out")
    
    # 发送停止命令
    run_command("ros2 topic pub /cmd_vel geometry_msgs/Twist '{}' --once")
    
    # 5. 检查话题连接
    print("\n5️⃣ 检查话题连接...")
    topics_to_check = ['/cmd_vel', '/cmd_vel_out', '/ultrasonic/front', '/ultrasonic/back']
    
    for topic in topics_to_check:
        success, stdout, stderr = run_command(f"ros2 topic info {topic}")
        if success:
            pub_count = stdout.count('Publisher count:')
            sub_count = stdout.count('Subscription count:')
            print(f"    ✅ {topic}: 发布者{pub_count}, 订阅者{sub_count}")
        else:
            print(f"    ❌ {topic}: 话题不存在")
    
    print("\n💡 修复建议:")
    print("=" * 30)
    print("1. 如果传感器无数据:")
    print("   - 检查串口权限: sudo chmod 666 /dev/ttyCH343USB*")
    print("   - 检查硬件连接")
    print("   - 重启传感器节点")
    
    print("\n2. 如果传感器未激活:")
    print("   - 发送运动命令激活传感器")
    print("   - 检查传感器节点日志")
    
    print("\n3. 如果避障无响应:")
    print("   - 重新编译: colcon build --packages-select wheeltec_ultrasonic")
    print("   - 重启避障系统")
    print("   - 检查避障节点参数")
    
    print("\n4. 紧急修复:")
    print("   - 杀死所有节点: pkill -f ultrasonic")
    print("   - 重新启动系统")

if __name__ == "__main__":
    diagnose_and_fix()

