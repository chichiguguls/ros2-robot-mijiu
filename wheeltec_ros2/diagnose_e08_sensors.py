#!/usr/bin/env python3
"""
E08传感器硬件诊断工具
用于诊断为什么传感器一直返回0xFFFD异常值
"""

import serial
import time
import sys

class E08Diagnostics:
    def __init__(self, port='/dev/ultrasonic', baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.ser = None
        
    def connect(self):
        """连接串口"""
        try:
            self.ser = serial.Serial(self.port, self.baudrate, timeout=0.5)
            print(f"✅ 串口已连接: {self.port} @ {self.baudrate} bps")
            time.sleep(0.5)  # 等待串口稳定
            return True
        except Exception as e:
            print(f"❌ 串口连接失败: {e}")
            return False
    
    def send_trigger(self):
        """发送触发指令"""
        try:
            # E08受控模式触发指令
            self.ser.write(bytes([0xFF, 0xFF, 0x00]))
            self.ser.flush()
            return True
        except Exception as e:
            print(f"❌ 发送触发指令失败: {e}")
            return False
    
    def read_frame(self):
        """读取一帧数据"""
        try:
            # 清空缓冲区
            self.ser.reset_input_buffer()
            
            # 发送触发
            if not self.send_trigger():
                return None
            
            # 等待响应
            time.sleep(0.15)  # 给足够时间让传感器测量
            
            # 读取数据
            available = self.ser.in_waiting
            if available >= 10:
                data = self.ser.read(10)
                return list(data)
            else:
                print(f"⚠️  数据不足: 只有 {available} 字节")
                if available > 0:
                    partial = self.ser.read(available)
                    print(f"    部分数据: {' '.join([f'{b:02X}' for b in partial])}")
                return None
        except Exception as e:
            print(f"❌ 读取数据失败: {e}")
            return None
    
    def parse_frame(self, data):
        """解析数据帧"""
        if not data or len(data) < 10:
            return None
        
        # 验证帧头
        if data[0] != 0xFF:
            print(f"❌ 帧头错误: 0x{data[0]:02X} (期望: 0xFF)")
            return None
        
        # 验证校验和
        checksum_calc = sum(data[0:9]) & 0xFF
        checksum_recv = data[9]
        
        if checksum_calc != checksum_recv:
            print(f"⚠️  校验和错误: 计算=0x{checksum_calc:02X}, 接收=0x{checksum_recv:02X}")
        
        # 解析4个接口数据
        sensors = []
        for i in range(4):
            idx = 1 + i * 2
            value = (data[idx] << 8) | data[idx + 1]
            sensors.append(value)
        
        return sensors
    
    def diagnose_sensor_value(self, port, value):
        """诊断传感器值"""
        print(f"\n  接口{port}:", end='')
        
        if value == 0xFFFF:
            print(f" 0x{value:04X} = {value}mm")
            print(f"    ❌ 状态: 无传感器连接")
            print(f"    💡 建议: ")
            print(f"       - 检查接口{port}是否插入了DYP-A21传感器")
            print(f"       - 检查4根线(VCC/GND/TX/RX)是否插紧")
            return "未连接"
            
        elif value == 0xFFFD:
            print(f" 0x{value:04X} = {value}mm")
            print(f"    ⚠️  状态: 传感器异常/无响应")
            print(f"    💡 可能原因:")
            print(f"       1. DYP-A21传感器没有供电")
            print(f"       2. 传感器损坏")
            print(f"       3. 接线错误(TX/RX接反)")
            print(f"       4. E08接口{port}故障")
            print(f"    🔧 排查步骤:")
            print(f"       a) 用万用表测量VCC引脚电压(应该是5V)")
            print(f"       b) 将传感器换到另一个接口测试")
            print(f"       c) 检查传感器型号是否为DYP-A21")
            return "异常"
            
        elif value >= 20 and value <= 4000:
            print(f" 0x{value:04X} = {value}mm = {value/1000:.3f}m")
            print(f"    ✅ 状态: 正常工作")
            return "正常"
            
        else:
            print(f" 0x{value:04X} = {value}mm")
            print(f"    ⚠️  状态: 数值异常(超出量程)")
            return "异常值"
    
    def run_diagnostics(self):
        """运行完整诊断"""
        print("=" * 70)
        print("E08传感器硬件诊断工具")
        print("=" * 70)
        print()
        
        # 连接串口
        if not self.connect():
            return
        
        print("\n开始诊断... (将进行5次测试)\n")
        print("-" * 70)
        
        test_count = 5
        results = {1: [], 2: [], 3: [], 4: []}
        
        for i in range(test_count):
            print(f"\n【测试 {i+1}/{test_count}】")
            
            # 读取数据
            frame = self.read_frame()
            
            if frame is None:
                print("❌ 无法读取数据帧")
                time.sleep(0.5)
                continue
            
            # 打印原始数据
            hex_str = ' '.join([f'{b:02X}' for b in frame])
            print(f"原始数据: {hex_str}")
            
            # 解析数据
            sensors = self.parse_frame(frame)
            
            if sensors:
                for port in range(1, 5):
                    value = sensors[port - 1]
                    results[port].append(value)
                    status = self.diagnose_sensor_value(port, value)
            
            time.sleep(0.6)  # 等待下一次测试
        
        # 统计结果
        print("\n" + "=" * 70)
        print("诊断结果汇总")
        print("=" * 70)
        
        for port in range(1, 5):
            values = results[port]
            if not values:
                continue
            
            print(f"\n接口{port}:")
            
            # 统计各种状态
            ffff_count = sum(1 for v in values if v == 0xFFFF)
            fffd_count = sum(1 for v in values if v == 0xFFFD)
            normal_count = sum(1 for v in values if 20 <= v <= 4000)
            
            print(f"  测试次数: {len(values)}")
            print(f"  无连接(0xFFFF): {ffff_count} 次")
            print(f"  异常(0xFFFD):   {fffd_count} 次")
            print(f"  正常数据:        {normal_count} 次")
            
            # 给出诊断结论
            print(f"\n  🎯 诊断结论:", end='')
            
            if ffff_count == len(values):
                print(" 传感器未连接")
                print(f"     → 请在E08的接口{port}插入DYP-A21传感器")
                
            elif fffd_count == len(values):
                print(" 传感器已连接但无法正常工作 ⚠️")
                print(f"     → 这是你的问题所在!")
                print(f"     → 需要检查:")
                print(f"        1. DYP-A21是否正确供电(5V)")
                print(f"        2. 传感器是否损坏")
                print(f"        3. TX/RX线是否接反")
                
            elif normal_count == len(values):
                print(" 工作正常 ✅")
                
            else:
                print(" 工作不稳定")
                print(f"     → 建议检查接线和供电")
        
        # 硬件检查提示
        print("\n" + "=" * 70)
        print("📋 硬件检查清单")
        print("=" * 70)
        print("""
针对0xFFFD异常的重点检查项目:

1. ⚡ 电源检查 (最可能的原因)
   □ E08本身是否上电(有电源指示灯)
   □ 用万用表测量DYP-A21的VCC引脚: 应该是5V
   □ 检查GND是否正常接地
   
2. 🔌 接线检查
   □ 4根线(VCC/GND/TX/RX)是否全部插紧
   □ TX和RX是否接反了
   □ 接口是否松动
   
3. 🔧 传感器检查
   □ DYP-A21型号是否正确
   □ 传感器前方是否有遮挡物
   □ 尝试更换到另一个接口测试
   
4. 🖥️  E08配置检查
   □ 在Windows软件中能否看到正常数据
   □ E08是否设置为"受控输出模式"
   □ 波特率是否为9600
   
5. 🔄 交叉测试
   □ 将前方传感器换到接口2测试
   □ 如果接口2能显示数据,说明传感器正常
   □ 如果接口2也显示0xFFFD,说明传感器有问题
""")
        
        self.ser.close()
        print("\n诊断完成")
        print("=" * 70)

def main():
    print("\n🚀 正在启动E08传感器诊断工具...\n")
    
    # 检查串口
    port = '/dev/ultrasonic'
    import os
    if not os.path.exists(port):
        print(f"❌ 串口设备不存在: {port}")
        print("\n可用的串口设备:")
        import glob
        devices = glob.glob('/dev/ttyUSB*') + glob.glob('/dev/ttyCH343USB*')
        if devices:
            for dev in devices:
                print(f"  - {dev}")
            print(f"\n你可以修改脚本中的port变量,或创建符号链接:")
            print(f"  sudo ln -s {devices[0]} /dev/ultrasonic")
        else:
            print("  未找到串口设备")
        return
    
    # 检查权限
    if not os.access(port, os.R_OK | os.W_OK):
        print(f"⚠️  串口权限不足: {port}")
        print(f"请运行: sudo chmod 666 {port}")
        print("或者使用sudo运行本脚本")
        return
    
    # 运行诊断
    diag = E08Diagnostics(port)
    try:
        diag.run_diagnostics()
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断")
        if diag.ser and diag.ser.is_open:
            diag.ser.close()
    except Exception as e:
        print(f"\n❌ 诊断过程出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()

