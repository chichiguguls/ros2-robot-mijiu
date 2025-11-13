#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import subprocess
import time
import json
import os

def run_command(cmd, timeout=5):
    """运行命令并返回结果"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "命令超时"
    except Exception as e:
        return False, "", str(e)

def check_nodes():
    """检查ROS2节点状态"""
    print("🔍 检查ROS2节点状态")
    print("=" * 40)
    
    success, stdout, stderr = run_command("ros2 node list")
    if not success:
        print("❌ 无法获取节点列表")
        return False
    
    nodes = stdout.strip().split('\n')
    expected_nodes = [
        'front_ultrasonic_node',
        'back_ultrasonic_node', 
        'direction_based_avoidance_node'
    ]
    
    print("📋 当前运行的节点:")
    for node in nodes:
        if node.strip():
            print(f"  ✅ {node.strip()}")
    
    print("\n🎯 检查关键节点:")
    all_good = True
    for expected in expected_nodes:
        found = any(expected in node for node in nodes)
        if found:
            print(f"  ✅ {expected} - 运行中")
        else:
            print(f"  ❌ {expected} - 未找到")
            all_good = False
    
    return all_good

def check_topics():
    """检查ROS2话题状态"""
    print("\n🔍 检查ROS2话题状态")
    print("=" * 40)
    
    success, stdout, stderr = run_command("ros2 topic list")
    if not success:
        print("❌ 无法获取话题列表")
        return False
    
    topics = stdout.strip().split('\n')
    expected_topics = [
        '/ultrasonic/front',
        '/ultrasonic/back',
        '/cmd_vel',
        '/cmd_vel_out'
    ]
    
    print("🎯 检查关键话题:")
    all_good = True
    for expected in expected_topics:
        found = any(expected in topic for topic in topics)
        if found:
            print(f"  ✅ {expected} - 存在")
        else:
            print(f"  ❌ {expected} - 未找到")
            all_good = False
    
    return all_good

def check_sensor_data():
    """检查传感器数据"""
    print("\n🔍 检查传感器数据")
    print("=" * 40)
    
    sensors = [
        ('/ultrasonic/front', '前方传感器'),
        ('/ultrasonic/back', '后方传感器')
    ]
    
    all_good = True
    for topic, name in sensors:
        print(f"\n📡 测试 {name} ({topic}):")
        success, stdout, stderr = run_command(f"timeout 3 ros2 topic echo {topic} --once", timeout=5)
        
        if success and stdout.strip():
            # 解析距离数据
            lines = stdout.strip().split('\n')
            range_line = None
            for line in lines:
                if 'range:' in line:
                    range_line = line
                    break
            
            if range_line:
                try:
                    range_value = float(range_line.split(':')[1].strip())
                    print(f"  ✅ 数据正常: {range_value:.3f}m")
                    if range_value < 0.01 or range_value > 10.0:
                        print(f"  ⚠️ 距离值异常: {range_value:.3f}m")
                except:
                    print(f"  ⚠️ 数据格式异常: {range_line}")
            else:
                print(f"  ⚠️ 未找到距离数据")
                print(f"  原始输出: {stdout[:200]}...")
        else:
            print(f"  ❌ 无数据或超时")
            print(f"  错误: {stderr}")
            all_good = False
    
    return all_good

def check_avoidance_logic():
    """检查避障逻辑"""
    print("\n🔍 检查避障逻辑")
    print("=" * 40)
    
    # 检查cmd_vel_out话题
    print("📤 检查避障输出话题 (/cmd_vel_out):")
    success, stdout, stderr = run_command("timeout 3 ros2 topic echo /cmd_vel_out --once", timeout=5)
    
    if success and stdout.strip():
        print("  ✅ 避障输出话题有数据")
        print(f"  数据预览: {stdout[:200]}...")
    else:
        print("  ❌ 避障输出话题无数据")
        print(f"  错误: {stderr}")
        return False
    
    # 检查话题连接
    print("\n🔗 检查话题连接:")
    success, stdout, stderr = run_command("ros2 topic info /cmd_vel")
    if success:
        print("  /cmd_vel 话题信息:")
        print(f"    {stdout}")
    
    success, stdout, stderr = run_command("ros2 topic info /cmd_vel_out")
    if success:
        print("  /cmd_vel_out 话题信息:")
        print(f"    {stdout}")
    
    return True

def check_configuration():
    """检查配置文件"""
    print("\n🔍 检查配置文件")
    print("=" * 40)
    
    config_file = os.path.expanduser("~/.wheeltec_ultrasonic_ports.json")
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            print(f"✅ 配置文件存在: {config}")
            
            # 检查端口是否存在
            for name, port in config.items():
                if os.path.exists(port):
                    print(f"  ✅ {name} 端口存在: {port}")
                else:
                    print(f"  ❌ {name} 端口不存在: {port}")
        except Exception as e:
            print(f"❌ 配置文件读取失败: {e}")
    else:
        print("❌ 配置文件不存在")
    
    # 检查串口权限
    print("\n🔐 检查串口权限:")
    success, stdout, stderr = run_command("ls -la /dev/ttyCH343USB*")
    if success:
        print(stdout)
    else:
        print("❌ 无法查看串口设备")

def test_manual_command():
    """测试手动命令"""
    print("\n🧪 测试手动避障")
    print("=" * 40)
    
    print("📤 发送测试前进命令...")
    success, stdout, stderr = run_command("ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.1}}' --once")
    
    if success:
        print("✅ 命令发送成功")
        
        # 等待一下然后检查输出
        time.sleep(1)
        print("📥 检查避障输出...")
        success, stdout, stderr = run_command("timeout 2 ros2 topic echo /cmd_vel_out --once")
        
        if success and stdout.strip():
            print("✅ 避障系统有响应")
            print(f"输出: {stdout}")
        else:
            print("❌ 避障系统无响应")
            print(f"错误: {stderr}")
    else:
        print("❌ 命令发送失败")
        print(f"错误: {stderr}")
    
    # 发送停止命令
    run_command("ros2 topic pub /cmd_vel geometry_msgs/Twist '{}' --once")

def main():
    print("🔧 避障系统完整诊断")
    print("=" * 50)
    
    # 检查系统是否运行
    success, stdout, stderr = run_command("ros2 node list")
    if not success or not stdout.strip():
        print("❌ ROS2系统未运行或避障系统未启动")
        print("请先启动避障系统:")
        print("ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py")
        return
    
    # 执行各项检查
    checks = [
        ("节点状态", check_nodes),
        ("话题状态", check_topics), 
        ("传感器数据", check_sensor_data),
        ("避障逻辑", check_avoidance_logic),
        ("配置文件", check_configuration)
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"❌ {name} 检查失败: {e}")
            results[name] = False
    
    # 测试手动命令
    test_manual_command()
    
    # 总结报告
    print("\n📊 诊断报告")
    print("=" * 30)
    
    all_passed = True
    for name, passed in results.items():
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n💡 建议:")
    if not all_passed:
        print("❌ 系统存在问题，请根据上述检查结果修复")
        print("常见解决方案:")
        print("1. 重新编译: colcon build --packages-select wheeltec_ultrasonic")
        print("2. 检查串口权限: sudo chmod 666 /dev/ttyCH343USB*")
        print("3. 重启避障系统")
        print("4. 检查硬件连接")
    else:
        print("✅ 系统检查通过，如仍有问题请检查:")
        print("1. 障碍物距离是否在检测范围内(0.02-4.0m)")
        print("2. 传感器是否正确朝向")
        print("3. 避障参数是否合理")

if __name__ == "__main__":
    main()

