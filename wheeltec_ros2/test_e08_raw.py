#!/usr/bin/env python3
"""
E08 原始串口测试脚本
用于验证 E08 通信和传感器数据
"""

import serial
import time
import sys

def test_e08():
    """测试 E08 串口通信"""
    
    # 串口配置
    port = '/dev/ultrasonic'
    baudrate = 9600
    
    print("=" * 60)
    print("E08 原始串口测试")
    print("=" * 60)
    print(f"串口: {port}")
    print(f"波特率: {baudrate}")
    print()
    
    try:
        # 打开串口
        ser = serial.Serial(port, baudrate, timeout=1)
        print(f"✅ 串口打开成功")
        print()
        
        print("开始测试... (按 Ctrl+C 停止)")
        print("-" * 60)
        
        for i in range(20):  # 测试 20 次
            # 发送触发命令
            trigger_cmd = bytes([0xFF, 0xFF, 0x00])
            ser.write(trigger_cmd)
            ser.flush()
            print(f"\n[{i+1}] 发送触发: FF FF 00")
            
            # 等待响应
            time.sleep(0.1)
            
            # 读取数据
            if ser.in_waiting >= 10:
                data = ser.read(10)
                
                # 打印原始数据
                hex_str = ' '.join([f'{b:02X}' for b in data])
                print(f"    接收数据: {hex_str}")
                
                # 解析数据
                if data[0] == 0xFF:
                    # 解析各接口距离
                    dist1 = (data[1] << 8) | data[2]
                    dist2 = (data[3] << 8) | data[4]
                    dist3 = (data[5] << 8) | data[6]
                    dist4 = (data[7] << 8) | data[8]
                    
                    print(f"    接口1: {dist1:5d} mm ({dist1/1000:.3f} m)", end='')
                    if dist1 == 0xFFFF:
                        print(" ❌ 无传感器")
                    elif dist1 == 0xFFFD:
                        print(" ⚠️  异常值")
                    else:
                        print(" ✅ 正常")
                    
                    print(f"    接口2: {dist2:5d} mm ({dist2/1000:.3f} m)", end='')
                    if dist2 >= 0xFFFD:
                        print(" (未使用)")
                    else:
                        print()
                    
                    print(f"    接口3: {dist3:5d} mm ({dist3/1000:.3f} m)", end='')
                    if dist3 == 0xFFFF:
                        print(" ❌ 无传感器")
                    elif dist3 == 0xFFFD:
                        print(" ⚠️  异常值")
                    else:
                        print(" ✅ 正常")
                    
                    print(f"    接口4: {dist4:5d} mm ({dist4/1000:.3f} m)", end='')
                    if dist4 >= 0xFFFD:
                        print(" (未使用)")
                    else:
                        print()
                    
                    # 校验和
                    checksum_calc = sum(data[0:9]) & 0xFF
                    checksum_recv = data[9]
                    print(f"    校验和: 计算={checksum_calc:02X} 接收={checksum_recv:02X}", end='')
                    if checksum_calc == checksum_recv:
                        print(" ✅")
                    else:
                        print(" ❌")
                else:
                    print(f"    ⚠️  帧头错误: {data[0]:02X}")
            else:
                print(f"    ⚠️  无数据返回 (缓冲区: {ser.in_waiting} 字节)")
            
            time.sleep(0.4)  # 等待下一次测试
        
        ser.close()
        print()
        print("=" * 60)
        print("测试完成")
        print("=" * 60)
        
    except serial.SerialException as e:
        print(f"❌ 串口错误: {e}")
        print()
        print("请检查:")
        print("1. 串口设备是否存在: ls -la /dev/ultrasonic")
        print("2. 权限是否正确: sudo chmod 666 /dev/ultrasonic")
        print("3. 设备是否被其他程序占用")
        sys.exit(1)
    except KeyboardInterrupt:
        print()
        print("测试中断")
        if 'ser' in locals():
            ser.close()
        sys.exit(0)

if __name__ == '__main__':
    test_e08()

