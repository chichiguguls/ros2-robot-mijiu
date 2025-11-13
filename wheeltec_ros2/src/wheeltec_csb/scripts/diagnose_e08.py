#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
E08超声波模组串口诊断工具
用于验证E08数据格式和校验和
"""

import serial
import sys
import time
from typing import List

def find_serial_ports():
    """查找可用的串口"""
    import glob
    ports = []
    
    # 常见的串口设备路径
    patterns = ['/dev/ttyUSB*', '/dev/ttyCH343USB*', '/dev/ttyCH340USB*', '/dev/ttyACM*']
    
    for pattern in patterns:
        ports.extend(glob.glob(pattern))
    
    return sorted(set(ports))

def calculate_checksum(data: List[int]) -> int:
    """计算校验和"""
    return sum(data) & 0x00FF

def validate_frame(frame: List[int]) -> bool:
    """验证数据帧"""
    if len(frame) != 10:
        return False
    
    if frame[0] != 0xFF:
        return False
    
    calculated = calculate_checksum(frame[:-1])
    received = frame[-1]
    
    return calculated == received

def parse_distances(frame: List[int]) -> List[float]:
    """解析距离数据"""
    distances = []
    for i in range(4):
        idx = 1 + i * 2
        distance_mm = (frame[idx] << 8) | frame[idx + 1]
        distance_m = distance_mm / 1000.0
        distances.append(distance_m)
    return distances

def format_hex(data: List[int]) -> str:
    """格式化十六进制数据"""
    return ' '.join([f'{b:02X}' for b in data])

def main():
    print("=" * 60)
    print("  E08超声波模组串口诊断工具")
    print("=" * 60)
    
    # 查找串口
    ports = find_serial_ports()
    
    if not ports:
        print("❌ 未找到任何串口设备！")
        print("\n请检查：")
        print("  1. E08模组是否已连接")
        print("  2. USB转串口驱动是否已安装")
        print("  3. 是否有串口访问权限（sudo usermod -a -G dialout $USER）")
        sys.exit(1)
    
    print(f"\n找到 {len(ports)} 个串口设备：")
    for i, port in enumerate(ports, 1):
        print(f"  {i}. {port}")
    
    # 选择串口
    if len(ports) == 1:
        selected_port = ports[0]
        print(f"\n自动选择: {selected_port}")
    else:
        choice = input(f"\n请选择串口 (1-{len(ports)}): ")
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(ports):
                selected_port = ports[idx]
            else:
                print("❌ 无效选择")
                sys.exit(1)
        except ValueError:
            print("❌ 无效输入")
            sys.exit(1)
    
    print(f"\n连接到串口: {selected_port}")
    print("波特率: 9600")
    print("数据位: 8, 停止位: 1, 校验: 无")
    print("-" * 60)
    
    try:
        # 打开串口
        ser = serial.Serial(
            port=selected_port,
            baudrate=9600,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1
        )
        
        print("✅ 串口已打开\n")
        print("开始读取数据（按Ctrl+C退出）...\n")
        
        buffer = []
        frame_count = 0
        error_count = 0
        
        while True:
            if ser.in_waiting > 0:
                # 读取数据
                data = ser.read(ser.in_waiting)
                buffer.extend(data)
                
                # 查找帧头
                while len(buffer) >= 10:
                    # 找到0xFF
                    if buffer[0] == 0xFF:
                        # 提取一帧
                        frame = buffer[:10]
                        
                        # 验证
                        if validate_frame(frame):
                            frame_count += 1
                            distances = parse_distances(frame)
                            
                            print(f"[帧 {frame_count}] {format_hex(frame)}")
                            print(f"  接口1: {distances[0]:.3f}m ({int(distances[0]*1000)}mm)")
                            print(f"  接口2: {distances[1]:.3f}m ({int(distances[1]*1000)}mm)")
                            print(f"  接口3: {distances[2]:.3f}m ({int(distances[2]*1000)}mm)")
                            print(f"  接口4: {distances[3]:.3f}m ({int(distances[3]*1000)}mm)")
                            
                            # 校验和验证
                            calc_sum = calculate_checksum(frame[:-1])
                            print(f"  校验和: 0x{calc_sum:02X} (接收: 0x{frame[-1]:02X}) ✅")
                            print()
                            
                            buffer = buffer[10:]
                        else:
                            # 校验失败
                            error_count += 1
                            calc_sum = calculate_checksum(frame[:-1])
                            print(f"❌ [错误 {error_count}] 校验和失败: {format_hex(frame)}")
                            print(f"   计算: 0x{calc_sum:02X}, 接收: 0x{frame[-1]:02X}")
                            print()
                            
                            buffer = buffer[1:]  # 移除第一个字节，继续查找
                    else:
                        # 不是帧头，移除
                        buffer = buffer[1:]
                
                # 清理过大的缓冲区
                if len(buffer) > 100:
                    buffer = buffer[-50:]
            
            time.sleep(0.01)
    
    except serial.SerialException as e:
        print(f"\n❌ 串口错误: {e}")
        print("\n可能的原因：")
        print("  1. 串口被其他程序占用")
        print("  2. 没有串口访问权限")
        print("  3. 串口设备已断开")
        sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\n" + "=" * 60)
        print(f"统计信息:")
        print(f"  有效帧: {frame_count}")
        print(f"  错误帧: {error_count}")
        if frame_count + error_count > 0:
            success_rate = frame_count / (frame_count + error_count) * 100
            print(f"  成功率: {success_rate:.1f}%")
        print("=" * 60)
        print("\n✅ 诊断完成")
    
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print("串口已关闭")

if __name__ == '__main__':
    main()


