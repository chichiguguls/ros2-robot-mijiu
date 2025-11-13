#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import serial
import time
import json

def check_port_permissions(port):
    """检查串口权限"""
    try:
        stat_info = os.stat(port)
        mode = oct(stat_info.st_mode)[-3:]
        return mode
    except Exception as e:
        return f"错误: {e}"

def test_port_connection(port, baudrate=115200):
    """测试串口连接"""
    try:
        ser = serial.Serial(port, baudrate, timeout=1)
        ser.close()
        return "✅ 可连接"
    except serial.SerialException as e:
        return f"❌ 连接失败: {e}"
    except Exception as e:
        return f"❌ 未知错误: {e}"

def send_dyp_query(port, baudrate=115200):
    """发送DYP-A21查询命令并读取响应"""
    try:
        ser = serial.Serial(port, baudrate, timeout=2)
        
        # DYP-A21查询命令
        query_cmd = bytes([0xFF, 0x03, 0x01, 0x00, 0x00, 0x01, 0x90, 0x28])
        
        print(f"📤 向 {port} 发送查询: {' '.join([f'{b:02X}' for b in query_cmd])}")
        ser.write(query_cmd)
        
        # 等待响应
        time.sleep(0.1)
        
        if ser.in_waiting > 0:
            response = ser.read(ser.in_waiting)
            hex_response = ' '.join([f'{b:02X}' for b in response])
            print(f"📥 {port} 响应: {hex_response} ({len(response)}字节)")
            
            # 解析距离数据
            if len(response) >= 4 and response[0] == 0xFF:
                if response[1] in [0x00, 0x01, 0x04]:  # 有效的数据类型
                    distance_raw = (response[2] << 8) | response[3]
                    distance_m = distance_raw / 10000.0
                    print(f"🎯 {port} 距离: {distance_m:.3f}m ({distance_raw})")
                    ser.close()
                    return f"✅ 有数据: {distance_m:.3f}m"
            
            ser.close()
            return f"⚠️ 有响应但格式不对: {hex_response}"
        else:
            print(f"⏰ {port} 无响应")
            ser.close()
            return "❌ 无响应"
            
    except Exception as e:
        return f"❌ 测试失败: {e}"

def main():
    print("🔍 超声波雷达串口检查工具")
    print("=" * 50)
    
    # 检查所有CH343端口
    ch343_ports = []
    for i in range(10):
        port = f"/dev/ttyCH343USB{i}"
        if os.path.exists(port):
            ch343_ports.append(port)
    
    if not ch343_ports:
        print("❌ 未找到任何CH343USB端口")
        return
    
    print(f"📡 发现 {len(ch343_ports)} 个CH343端口:")
    for port in ch343_ports:
        print(f"  {port}")
    
    print("\n📋 端口状态检查:")
    print("-" * 50)
    
    for port in ch343_ports:
        print(f"\n🔌 检查端口: {port}")
        
        # 检查权限
        permissions = check_port_permissions(port)
        print(f"  权限: {permissions}")
        
        # 检查连接
        connection = test_port_connection(port)
        print(f"  连接: {connection}")
        
        # 测试数据通信
        if "可连接" in connection:
            data_test = send_dyp_query(port)
            print(f"  数据: {data_test}")
        else:
            print(f"  数据: ⏭️ 跳过（连接失败）")
    
    # 检查配置文件
    config_file = os.path.expanduser("~/.wheeltec_ultrasonic_ports.json")
    print(f"\n📄 配置文件检查: {config_file}")
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            print(f"  当前配置: {config}")
        except Exception as e:
            print(f"  ❌ 读取失败: {e}")
    else:
        print("  ⚠️ 配置文件不存在")
    
    print("\n💡 解决方案建议:")
    print("-" * 30)
    print("1. 权限问题: sudo chmod 666 /dev/ttyCH343USB*")
    print("2. 重新配置: ./src/wheeltec_ultrasonic/scripts/setup_ultrasonic_ports.sh --setup")
    print("3. 检查硬件连接和USB线缆")
    print("4. 重启设备或重新插拔USB")

if __name__ == "__main__":
    main()

