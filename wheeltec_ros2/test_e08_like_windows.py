#!/usr/bin/env python3
"""
模拟Windows软件的E08通信方式
测试为什么Linux收到0xFFFD而Windows正常
"""

import serial
import time
import sys

def test_like_windows():
    """模拟Windows软件的通信方式"""
    
    port = '/dev/ultrasonic'
    baudrate = 9600
    
    print("=" * 70)
    print("模拟Windows E08通信测试")
    print("=" * 70)
    print()
    print(f"串口: {port}")
    print(f"波特率: {baudrate}")
    print()
    
    try:
        # 打开串口 - 使用与Windows相同的配置
        ser = serial.Serial(
            port=port,
            baudrate=baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=0.5,
            xonxoff=False,
            rtscts=False,
            dsrdtr=False
        )
        
        print(f"✅ 串口已打开")
        print()
        
        # 清空缓冲区
        ser.reset_input_buffer()
        ser.reset_output_buffer()
        time.sleep(0.1)
        
        print("开始测试... (按 Ctrl+C 停止)")
        print("-" * 70)
        
        for test_num in range(20):
            print(f"\n【测试 {test_num + 1}】")
            
            # 清空输入缓冲区
            ser.reset_input_buffer()
            
            # 发送触发指令 (单字节 0xFF)
            trigger = bytes([0xFF])
            bytes_written = ser.write(trigger)
            ser.flush()  # 确保数据发送出去
            
            print(f"  TX: FF ({bytes_written}字节已发送)")
            
            # 等待响应 (200ms)
            time.sleep(0.2)
            
            # 读取数据
            available = ser.in_waiting
            if available >= 10:
                data = ser.read(available)
                hex_str = ' '.join([f'{b:02X}' for b in data])
                print(f"  RX: {hex_str} ({len(data)}字节)")
                
                # 解析数据 (10字节格式)
                if len(data) >= 10 and data[0] == 0xFF:
                    print()
                    
                    # 接口1
                    port1_val = (data[1] << 8) | data[2]
                    print(f"    接口1: 0x{data[1]:02X}{data[2]:02X} = {port1_val}mm", end='')
                    if port1_val == 0xFFFD:
                        print(" ⚠️  异常!")
                    elif port1_val == 0xFFFF:
                        print(" (未连接)")
                    elif 20 <= port1_val <= 4000:
                        print(f" = {port1_val/1000:.3f}m ✅")
                    else:
                        print()
                    
                    # 接口2
                    port2_val = (data[3] << 8) | data[4]
                    print(f"    接口2: 0x{data[3]:02X}{data[4]:02X} = {port2_val}mm", end='')
                    if port2_val == 0xFFFF:
                        print(" (未连接)")
                    elif 20 <= port2_val <= 4000:
                        print(f" = {port2_val/1000:.3f}m ✅")
                    else:
                        print()
                    
                    # 接口3
                    port3_val = (data[5] << 8) | data[6]
                    print(f"    接口3: 0x{data[5]:02X}{data[6]:02X} = {port3_val}mm", end='')
                    if port3_val == 0xFFFD:
                        print(" ⚠️  异常!")
                    elif port3_val == 0xFFFF:
                        print(" (未连接)")
                    elif 20 <= port3_val <= 4000:
                        print(f" = {port3_val/1000:.3f}m ✅")
                    else:
                        print()
                    
                    # 接口4
                    port4_val = (data[7] << 8) | data[8]
                    print(f"    接口4: 0x{data[7]:02X}{data[8]:02X} = {port4_val}mm", end='')
                    if port4_val == 0xFFFF:
                        print(" (未连接)")
                    elif 20 <= port4_val <= 4000:
                        print(f" = {port4_val/1000:.3f}m ✅")
                    else:
                        print()
                    
                    # 校验和
                    checksum_calc = sum(data[0:9]) & 0xFF
                    checksum_recv = data[9]
                    print(f"    校验和: 0x{checksum_recv:02X}", end='')
                    if checksum_calc == checksum_recv:
                        print(" ✅")
                    else:
                        print(f" ❌ (期望: 0x{checksum_calc:02X})")
                    
            elif available > 0:
                data = ser.read(available)
                hex_str = ' '.join([f'{b:02X}' for b in data])
                print(f"  RX: {hex_str} ({len(data)}字节) ⚠️  数据不完整")
            else:
                print(f"  RX: 无数据")
            
            # 等待一段时间再进行下次测试
            time.sleep(0.3)
        
        ser.close()
        
        print()
        print("=" * 70)
        print("测试完成")
        print("=" * 70)
        print()
        print("📊 分析:")
        print()
        print("如果看到:")
        print("  ✅ 接口1和接口3显示正常距离 → Linux通信正常!")
        print("  ⚠️  接口1和接口3仍然是0xFFFD → 需要进一步排查")
        print()
        
    except serial.SerialException as e:
        print(f"❌ 串口错误: {e}")
        print()
        print("请检查:")
        print("  1. 串口是否存在: ls -la /dev/ultrasonic")
        print("  2. 权限是否正确: sudo chmod 666 /dev/ultrasonic")
        print("  3. 是否有其他程序占用串口")
        sys.exit(1)
    except KeyboardInterrupt:
        print()
        print("\n测试中断")
        if 'ser' in locals() and ser.is_open:
            ser.close()
        sys.exit(0)

if __name__ == '__main__':
    test_like_windows()


