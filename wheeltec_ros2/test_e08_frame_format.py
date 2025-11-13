#!/usr/bin/env python3
"""
E08数据帧格式测试工具
根据配置软件设置测试正确的数据格式
"""

import serial
import time
import sys

def test_e08_frame():
    """测试E08数据帧格式"""
    
    port = '/dev/ultrasonic'
    baudrate = 9600
    
    print("=" * 70)
    print("E08 数据帧格式测试")
    print("=" * 70)
    print()
    print("配置:")
    print("  触发指令: 0xFF (单字节)")
    print("  数据起始位置: 2")
    print("  数据个数: 4")
    print("  数据位: 16位, 高位在前")
    print("  帧格式: FF + 地址(1字节) + 数据(8字节) + 校验(1字节) = 11字节")
    print()
    print("-" * 70)
    
    try:
        # 打开串口
        ser = serial.Serial(port, baudrate, timeout=0.5)
        print(f"✅ 串口已打开: {port} @ {baudrate} bps")
        print()
        
        print("开始测试... (按 Ctrl+C 停止)")
        print("-" * 70)
        
        for test_num in range(10):
            print(f"\n【测试 {test_num + 1}】")
            
            # 清空缓冲区
            ser.reset_input_buffer()
            
            # 发送触发指令 (单字节 0xFF)
            trigger = bytes([0xFF])
            ser.write(trigger)
            ser.flush()
            print("  → 发送触发: FF")
            
            # 等待响应 (150ms)
            time.sleep(0.15)
            
            # 读取数据
            available = ser.in_waiting
            if available > 0:
                data = ser.read(available)
                hex_str = ' '.join([f'{b:02X}' for b in data])
                print(f"  ← 接收 {len(data)} 字节: {hex_str}")
                
                # 尝试解析11字节格式
                if len(data) >= 11:
                    print()
                    print("  解析 (11字节格式):")
                    
                    # 查找帧头
                    frame_found = False
                    for i in range(len(data) - 10):
                        if data[i] == 0xFF:
                            frame = data[i:i+11]
                            
                            print(f"    帧头: 0x{frame[0]:02X}")
                            print(f"    地址: 0x{frame[1]:02X}")
                            
                            # 解析4个接口数据 (从位置2开始)
                            for port in range(1, 5):
                                idx = 2 + (port - 1) * 2
                                if idx + 1 < len(frame):
                                    value = (frame[idx] << 8) | frame[idx + 1]
                                    print(f"    接口{port}: [位置{idx},{idx+1}] = 0x{frame[idx]:02X}{frame[idx+1]:02X} = {value}mm = {value/1000:.3f}m", end='')
                                    
                                    if value == 0xFFFF:
                                        print(" (未连接)")
                                    elif value == 0xFFFD:
                                        print(" ⚠️  异常!")
                                    elif value >= 20 and value <= 4000:
                                        print(" ✅")
                                    else:
                                        print(" (超出范围)")
                            
                            # 校验和
                            checksum_calc = sum(frame[0:10]) & 0xFF
                            checksum_recv = frame[10]
                            print(f"    校验和: 计算=0x{checksum_calc:02X}, 接收=0x{checksum_recv:02X}", end='')
                            if checksum_calc == checksum_recv:
                                print(" ✅")
                            else:
                                print(" ❌")
                            
                            frame_found = True
                            break
                    
                    if not frame_found:
                        print("  ⚠️  未找到有效的数据帧")
                
                # 尝试解析10字节格式(旧格式)
                elif len(data) >= 10:
                    print()
                    print("  解析 (10字节格式):")
                    
                    for i in range(len(data) - 9):
                        if data[i] == 0xFF:
                            frame = data[i:i+10]
                            
                            print(f"    帧头: 0x{frame[0]:02X}")
                            
                            # 解析4个接口数据 (从位置1开始)
                            for port in range(1, 5):
                                idx = 1 + (port - 1) * 2
                                if idx + 1 < len(frame):
                                    value = (frame[idx] << 8) | frame[idx + 1]
                                    print(f"    接口{port}: [位置{idx},{idx+1}] = 0x{frame[idx]:02X}{frame[idx+1]:02X} = {value}mm = {value/1000:.3f}m", end='')
                                    
                                    if value == 0xFFFF:
                                        print(" (未连接)")
                                    elif value == 0xFFFD:
                                        print(" ⚠️  异常!")
                                    elif value >= 20 and value <= 4000:
                                        print(" ✅")
                                    else:
                                        print(" (超出范围)")
                            
                            # 校验和
                            checksum_calc = sum(frame[0:9]) & 0xFF
                            checksum_recv = frame[9]
                            print(f"    校验和: 计算=0x{checksum_calc:02X}, 接收=0x{checksum_recv:02X}", end='')
                            if checksum_calc == checksum_recv:
                                print(" ✅")
                            else:
                                print(" ❌")
                            
                            break
                
            else:
                print("  ← 无数据返回")
            
            time.sleep(0.5)  # 等待下一次测试
        
        ser.close()
        
        print()
        print("=" * 70)
        print("测试完成")
        print("=" * 70)
        print()
        print("📋 结论:")
        print()
        print("如果看到:")
        print("  1. 数据帧正常接收且长度正确 → E08通信正常")
        print("  2. 接口值为0xFFFD → 传感器硬件问题(供电/接线)")
        print("  3. 接口值为0xFFFF → 该接口未连接传感器")
        print("  4. 接口值在20-4000范围 → 传感器工作正常")
        print()
        print("如果持续显示0xFFFD,请检查:")
        print("  ✓ DYP-A21传感器5V供电是否正常")
        print("  ✓ TX/RX信号线是否接反")
        print("  ✓ 4根线是否插紧")
        print("  ✓ 传感器是否损坏(用万用表测试)")
        print()
        
    except serial.SerialException as e:
        print(f"❌ 串口错误: {e}")
        print()
        print("请检查:")
        print("  1. 串口是否存在: ls -la /dev/ultrasonic")
        print("  2. 权限是否正确: sudo chmod 666 /dev/ultrasonic")
        print("  3. 设备是否被占用")
        sys.exit(1)
    except KeyboardInterrupt:
        print()
        print("测试中断")
        if ser and ser.is_open:
            ser.close()
        sys.exit(0)

if __name__ == '__main__':
    test_e08_frame()

