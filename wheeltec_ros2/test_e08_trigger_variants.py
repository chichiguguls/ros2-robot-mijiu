#!/usr/bin/env python3
"""
测试不同的触发指令格式
找出Windows实际使用的触发方式
"""

import serial
import time
import sys

def test_trigger_variants():
    """测试多种触发指令格式"""
    
    port = '/dev/ultrasonic'
    baudrate = 9600
    
    print("=" * 70)
    print("E08 触发指令格式测试")
    print("=" * 70)
    print()
    
    try:
        ser = serial.Serial(port, baudrate, timeout=0.5)
        print(f"✅ 串口已打开: {port} @ {baudrate} bps")
        print()
        
        # 测试不同的触发指令
        test_cases = [
            ("方式1: 十六进制 0xFF (1字节)", bytes([0xFF])),
            ("方式2: ASCII 'FF' (2字节)", b'FF'),
            ("方式3: 十六进制 0xFF 0xFF 0x00 (3字节)", bytes([0xFF, 0xFF, 0x00])),
            ("方式4: 十六进制 0xFF + CRC16 (3字节)", None),  # 需要计算CRC
        ]
        
        for test_name, trigger_cmd in test_cases:
            if trigger_cmd is None:
                # 计算Modbus CRC16
                data = bytes([0xFF])
                crc = calculate_modbus_crc16(data)
                trigger_cmd = data + crc
            
            print(f"\n{'=' * 70}")
            print(f"测试: {test_name}")
            print(f"{'=' * 70}")
            
            for i in range(3):
                print(f"\n  [{i+1}/3]", end=' ')
                
                # 清空缓冲区
                ser.reset_input_buffer()
                
                # 发送触发指令
                bytes_sent = ser.write(trigger_cmd)
                ser.flush()
                
                hex_str = ' '.join([f'{b:02X}' for b in trigger_cmd])
                print(f"TX: {hex_str} ({bytes_sent}字节)")
                
                # 等待响应
                time.sleep(0.2)
                
                # 读取数据
                available = ser.in_waiting
                if available >= 10:
                    data = ser.read(available)
                    hex_str = ' '.join([f'{b:02X}' for b in data])
                    print(f"       RX: {hex_str} ({len(data)}字节)")
                    
                    # 解析接口1和接口3
                    if len(data) >= 10 and data[0] == 0xFF:
                        port1 = (data[1] << 8) | data[2]
                        port3 = (data[5] << 8) | data[6]
                        
                        print(f"       接口1: {port1}mm", end='')
                        if port1 == 0xFFFD:
                            print(" ⚠️  异常")
                        elif port1 >= 20 and port1 <= 4000:
                            print(f" ✅ 正常 ({port1/1000:.3f}m)")
                        else:
                            print()
                        
                        print(f"       接口3: {port3}mm", end='')
                        if port3 == 0xFFFD:
                            print(" ⚠️  异常")
                        elif port3 >= 20 and port3 <= 4000:
                            print(f" ✅ 正常 ({port3/1000:.3f}m)")
                        else:
                            print()
                        
                        # 判断是否成功
                        if port1 != 0xFFFD and port1 != 0xFFFF and port3 != 0xFFFD and port3 != 0xFFFF:
                            print(f"\n  🎉 成功! 这个触发方式有效!")
                
                elif available > 0:
                    data = ser.read(available)
                    hex_str = ' '.join([f'{b:02X}' for b in data])
                    print(f"       RX: {hex_str} ({len(data)}字节) - 数据不完整")
                else:
                    print(f"       RX: 无数据")
                
                time.sleep(0.3)
        
        ser.close()
        
        print()
        print("=" * 70)
        print("测试完成")
        print("=" * 70)
        print()
        print("📊 请查看哪种方式能收到正常数据!")
        print()
        
    except serial.SerialException as e:
        print(f"❌ 串口错误: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n测试中断")
        if 'ser' in locals() and ser.is_open:
            ser.close()
        sys.exit(0)

def calculate_modbus_crc16(data):
    """计算Modbus CRC16校验"""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    # 返回低字节在前,高字节在后
    return bytes([crc & 0xFF, (crc >> 8) & 0xFF])

if __name__ == '__main__':
    test_trigger_variants()


