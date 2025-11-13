#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E08四合一超声波雷达直接读取测试脚本
支持两种模式：
1. UART自动输出模式（默认）
2. Modbus RTU模式（需要主动查询）
"""

import serial
import struct
import time
import sys

class E08Reader:
    def __init__(self, port='/dev/ultrasonic', baudrate=9600):
        """
        初始化E08读取器
        
        Args:
            port: 串口设备路径
            baudrate: 波特率（默认9600）
        """
        self.port = port
        self.baudrate = baudrate
        self.ser = None
        
    def open(self):
        """打开串口"""
        try:
            self.ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=1.0
            )
            print(f"✅ 串口打开成功: {self.port} @ {self.baudrate}bps")
            return True
        except Exception as e:
            print(f"❌ 串口打开失败: {e}")
            return False
    
    def close(self):
        """关闭串口"""
        if self.ser and self.ser.is_open:
            self.ser.close()
            print("串口已关闭")
    
    def parse_uart_frame(self, data):
        """
        解析UART自动输出模式的数据帧
        
        格式: FF Data1_H Data1_L Data2_H Data2_L Data3_H Data3_L Data4_H Data4_L SUM
        
        Args:
            data: 10字节数据
            
        Returns:
            (port1, port2, port3, port4): 四个接口的距离(mm)，如果校验失败返回None
        """
        if len(data) != 10:
            print(f"⚠️  数据长度错误: {len(data)} (期望10字节)")
            return None
        
        # 检查帧头
        if data[0] != 0xFF:
            print(f"⚠️  帧头错误: 0x{data[0]:02X} (期望0xFF)")
            return None
        
        # 计算校验和
        checksum_calc = sum(data[0:9]) & 0xFF
        checksum_recv = data[9]
        
        if checksum_calc != checksum_recv:
            print(f"⚠️  校验和错误: 计算=0x{checksum_calc:02X}, 接收=0x{checksum_recv:02X}")
            return None
        
        # 解析4个接口的数据（高字节在前）
        port1 = (data[1] << 8) | data[2]  # 接口1
        port2 = (data[3] << 8) | data[4]  # 接口2
        port3 = (data[5] << 8) | data[6]  # 接口3
        port4 = (data[7] << 8) | data[8]  # 接口4
        
        return (port1, port2, port3, port4)
    
    def read_uart_mode(self, duration=10):
        """
        UART自动输出模式：被动接收数据
        
        Args:
            duration: 读取持续时间（秒）
        """
        print("\n" + "="*60)
        print("🔵 模式: UART自动输出模式")
        print("📡 等待E08自动发送数据...")
        print("="*60 + "\n")
        
        start_time = time.time()
        frame_count = 0
        error_count = 0
        
        while (time.time() - start_time) < duration:
            try:
                # 查找帧头 0xFF
                if self.ser.in_waiting > 0:
                    byte = self.ser.read(1)
                    
                    if byte[0] == 0xFF:
                        # 读取剩余9字节
                        remaining = self.ser.read(9)
                        
                        if len(remaining) == 9:
                            frame = byte + remaining
                            frame_count += 1
                            
                            # 显示原始数据
                            hex_str = ' '.join([f'{b:02X}' for b in frame])
                            print(f"\n[帧 {frame_count}] 原始数据: {hex_str}")
                            
                            # 解析数据
                            result = self.parse_uart_frame(frame)
                            
                            if result:
                                port1, port2, port3, port4 = result
                                print(f"  ✅ 接口1(前方): {port1:4d}mm = {port1/1000.0:.3f}m")
                                print(f"  ✅ 接口2(中部): {port2:4d}mm = {port2/1000.0:.3f}m")
                                print(f"  ✅ 接口3(后方): {port3:4d}mm = {port3/1000.0:.3f}m")
                                print(f"  ⚪ 接口4(未用): {port4:4d}mm = {port4/1000.0:.3f}m")
                            else:
                                error_count += 1
                        else:
                            print(f"⚠️  数据不完整: 只读到{len(remaining)}字节")
                            error_count += 1
                            
            except Exception as e:
                print(f"❌ 读取错误: {e}")
                error_count += 1
                time.sleep(0.1)
        
        print("\n" + "="*60)
        print(f"📊 统计结果:")
        print(f"  总帧数: {frame_count}")
        print(f"  错误数: {error_count}")
        if frame_count > 0:
            print(f"  成功率: {(frame_count-error_count)/frame_count*100:.1f}%")
        print("="*60)
    
    def send_modbus_request(self, slave_addr=0x01, register=0x0106, count=4):
        """
        发送Modbus RTU读取请求
        
        Args:
            slave_addr: 从机地址（默认0x01）
            register: 起始寄存器地址（0x0106是接口1数据）
            count: 读取寄存器数量（4个接口）
        """
        # 功能码 0x03 = 读保持寄存器
        func_code = 0x03
        
        # 构建请求帧
        request = bytearray([
            slave_addr,
            func_code,
            (register >> 8) & 0xFF,  # 寄存器地址高字节
            register & 0xFF,          # 寄存器地址低字节
            (count >> 8) & 0xFF,      # 数量高字节
            count & 0xFF              # 数量低字节
        ])
        
        # 计算CRC16
        crc = self.calculate_crc16(request)
        request.append(crc & 0xFF)        # CRC低字节
        request.append((crc >> 8) & 0xFF) # CRC高字节
        
        # 发送
        self.ser.write(request)
        
    def calculate_crc16(self, data):
        """计算Modbus CRC16"""
        crc = 0xFFFF
        for byte in data:
            crc ^= byte
            for _ in range(8):
                if crc & 0x0001:
                    crc = (crc >> 1) ^ 0xA001
                else:
                    crc >>= 1
        return crc
    
    def read_modbus_mode(self, duration=10):
        """
        Modbus RTU模式：主动查询
        
        Args:
            duration: 读取持续时间（秒）
        """
        print("\n" + "="*60)
        print("🟢 模式: Modbus RTU模式")
        print("📡 主动查询E08数据...")
        print("="*60 + "\n")
        
        start_time = time.time()
        query_count = 0
        
        while (time.time() - start_time) < duration:
            try:
                # 清空接收缓冲
                self.ser.reset_input_buffer()
                
                # 发送查询请求
                self.send_modbus_request(slave_addr=0x01, register=0x0106, count=4)
                query_count += 1
                
                # 等待响应
                time.sleep(0.1)
                
                if self.ser.in_waiting > 0:
                    response = self.ser.read(self.ser.in_waiting)
                    
                    # 显示原始响应
                    hex_str = ' '.join([f'{b:02X}' for b in response])
                    print(f"\n[查询 {query_count}] 响应: {hex_str}")
                    
                    # 解析Modbus响应
                    # 格式: [地址] [功能码] [字节数] [数据...] [CRC_L] [CRC_H]
                    if len(response) >= 13:  # 1+1+1+8+2=13字节
                        if response[0] == 0x01 and response[1] == 0x03:
                            byte_count = response[2]
                            if byte_count == 8:  # 4个寄存器 = 8字节
                                # 解析4个寄存器
                                port1 = (response[3] << 8) | response[4]
                                port2 = (response[5] << 8) | response[6]
                                port3 = (response[7] << 8) | response[8]
                                port4 = (response[9] << 8) | response[10]
                                
                                print(f"  ✅ 接口1(前方): {port1:4d}mm = {port1/1000.0:.3f}m")
                                print(f"  ✅ 接口2(中部): {port2:4d}mm = {port2/1000.0:.3f}m")
                                print(f"  ✅ 接口3(后方): {port3:4d}mm = {port3/1000.0:.3f}m")
                                print(f"  ⚪ 接口4(未用): {port4:4d}mm = {port4/1000.0:.3f}m")
                else:
                    print(f"⚠️  [查询 {query_count}] 无响应")
                
                # 间隔500ms（与触发周期一致）
                time.sleep(0.5)
                
            except Exception as e:
                print(f"❌ 查询错误: {e}")
                time.sleep(0.5)
        
        print("\n" + "="*60)
        print(f"📊 统计结果:")
        print(f"  总查询数: {query_count}")
        print("="*60)


def main():
    """主函数"""
    print("="*60)
    print("  E08四合一超声波雷达 - 直接读取测试")
    print("="*60)
    
    # 串口配置
    port = '/dev/ultrasonic'
    baudrate = 9600
    
    # 创建读取器
    reader = E08Reader(port=port, baudrate=baudrate)
    
    # 打开串口
    if not reader.open():
        print("\n❌ 无法打开串口，请检查:")
        print(f"  1. 串口设备是否存在: ls -la {port}")
        print(f"  2. 串口权限是否正确: sudo chmod 666 {port}")
        print(f"  3. E08是否上电")
        return
    
    try:
        # 菜单选择
        print("\n请选择测试模式:")
        print("  1) UART自动输出模式（推荐，E08自动发送数据）")
        print("  2) Modbus RTU模式（主动查询）")
        print("  3) 自动检测模式")
        
        choice = input("\n请输入选项 [1-3]: ").strip()
        
        if choice == '1':
            # UART自动输出模式
            reader.read_uart_mode(duration=10)
            
        elif choice == '2':
            # Modbus RTU模式
            reader.read_modbus_mode(duration=10)
            
        elif choice == '3':
            # 自动检测
            print("\n🔍 自动检测模式...")
            print("先尝试UART模式（等待5秒）...")
            
            # 尝试UART模式
            reader.read_uart_mode(duration=5)
            
            print("\n如果上面没有数据，尝试Modbus模式...")
            time.sleep(2)
            
            # 尝试Modbus模式
            reader.read_modbus_mode(duration=5)
        else:
            print("❌ 无效选项")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断")
    
    finally:
        reader.close()
        print("\n测试结束")


if __name__ == '__main__':
    main()

