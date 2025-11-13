#!/usr/bin/env python3
"""
电池百分比计算节点
根据Wheeltec 2A放电曲线，将电压转换为电量百分比
作者：Wheeltec Team
日期：2025-10-18
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, Int8
import numpy as np


class BatteryPercentageNode(Node):
    def __init__(self):
        super().__init__('battery_percentage_node')
        
        # 订阅电压话题
        self.voltage_sub = self.create_subscription(
            Float32,
            '/PowerVoltage',
            self.voltage_callback,
            10
        )
        
        # 发布电量百分比话题
        self.percentage_pub = self.create_publisher(Int8, '/BatteryPercentage', 10)
        
        # 根据您提供的2A放电曲线建立电压-电量对应表
        # 这是基于图表的实测数据点
        self.voltage_table = np.array([
            # [电压(V), 电量(%)]
            [24.5, 100],  # 满电
            [24.0, 95],   
            [23.5, 90],
            [23.0, 85],
            [22.8, 80],
            [22.6, 75],
            [22.5, 70],
            [22.4, 65],
            [22.3, 60],
            [22.2, 55],
            [22.1, 50],
            [22.0, 45],
            [21.9, 40],
            [21.8, 35],
            [21.7, 30],
            [21.6, 25],
            [21.5, 20],
            [21.3, 15],   # 开始快速下降
            [21.0, 10],
            [20.5, 5],
            [20.0, 2],
            [16.0, 0]     # 完全放电（保护电压）
        ])
        
        # 平滑滤波参数
        self.voltage_history = []
        self.history_size = 5
        
        self.get_logger().info('🔋 电池百分比计算节点已启动')
        self.get_logger().info('   订阅: /PowerVoltage')
        self.get_logger().info('   发布: /BatteryPercentage')
    
    def voltage_callback(self, msg: Float32):
        """电压回调，计算并发布电量百分比"""
        voltage = msg.data
        
        # 添加到历史记录进行平滑
        self.voltage_history.append(voltage)
        if len(self.voltage_history) > self.history_size:
            self.voltage_history.pop(0)
        
        # 使用平均电压计算（更稳定）
        avg_voltage = np.mean(self.voltage_history)
        
        # 计算电量百分比
        percentage = self.voltage_to_percentage(avg_voltage)
        
        # 发布百分比
        percentage_msg = Int8()
        percentage_msg.data = int(percentage)
        self.percentage_pub.publish(percentage_msg)
        
        # 定期打印日志（每10次）
        if not hasattr(self, 'count'):
            self.count = 0
        self.count += 1
        
        if self.count % 10 == 0:
            status = self.get_battery_status(percentage)
            self.get_logger().info(
                f'电压: {avg_voltage:.2f}V | 电量: {percentage:.0f}% | 状态: {status}'
            )
    
    def voltage_to_percentage(self, voltage: float) -> float:
        """
        根据电压计算电量百分比
        使用线性插值，基于2A放电曲线
        """
        # 处理边界情况
        if voltage >= self.voltage_table[0, 0]:  # >= 24.5V
            return 100.0
        if voltage <= self.voltage_table[-1, 0]:  # <= 16.0V
            return 0.0
        
        # 线性插值
        percentage = np.interp(
            voltage,
            self.voltage_table[:, 0][::-1],  # 电压（升序）
            self.voltage_table[:, 1][::-1]   # 百分比（升序）
        )
        
        return max(0.0, min(100.0, percentage))
    
    def get_battery_status(self, percentage: float) -> str:
        """根据电量百分比返回状态描述"""
        if percentage >= 80:
            return "🔋 良好"
        elif percentage >= 60:
            return "🔋 正常"
        elif percentage >= 40:
            return "🟡 中等"
        elif percentage >= 20:
            return "⚠️ 偏低"
        elif percentage >= 10:
            return "⚠️ 较低"
        else:
            return "❌ 低电量"


def main(args=None):
    rclpy.init(args=args)
    node = BatteryPercentageNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()




