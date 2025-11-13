#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
里程计参数调整脚本
"""

import os
import sys
import yaml
import shutil
from datetime import datetime

def backup_file(file_path):
    """备份原文件"""
    backup_path = f"{file_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(file_path, backup_path)
    print(f"原文件已备份到: {backup_path}")

def update_odometry_params(robot_type, wheel_radius, wheel_separation):
    """更新里程计参数"""
    
    # 参数文件路径
    param_file = f"src/wheeltec_robot_nav2/param/wheeltec_params/param_{robot_type}.yaml"
    
    if not os.path.exists(param_file):
        print(f"错误: 找不到参数文件 {param_file}")
        print("可用的参数文件:")
        param_dir = "src/wheeltec_robot_nav2/param/wheeltec_params/"
        if os.path.exists(param_dir):
            for f in os.listdir(param_dir):
                if f.endswith('.yaml'):
                    print(f"  - {f}")
        return False
    
    # 备份原文件
    backup_file(param_file)
    
    # 读取文件内容
    with open(param_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 更新参数
    lines = content.split('\n')
    updated_lines = []
    
    for line in lines:
        if 'wheel_separation:' in line and not line.strip().startswith('#'):
            # 保持原有的缩进和注释
            indent = line[:len(line) - len(line.lstrip())]
            comment = ''
            if '#' in line:
                comment = ' ' + line.split('#', 1)[1]
            updated_lines.append(f"{indent}wheel_separation: {wheel_separation}{comment}")
            print(f"更新 wheel_separation: {wheel_separation}")
            
        elif 'wheel_radius:' in line and not line.strip().startswith('#'):
            # 保持原有的缩进和注释
            indent = line[:len(line) - len(line.lstrip())]
            comment = ''
            if '#' in line:
                comment = ' ' + line.split('#', 1)[1]
            updated_lines.append(f"{indent}wheel_radius: {wheel_radius}{comment}")
            print(f"更新 wheel_radius: {wheel_radius}")
            
        else:
            updated_lines.append(line)
    
    # 写回文件
    with open(param_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(updated_lines))
    
    print(f"参数文件已更新: {param_file}")
    return True

def main():
    print("=== 里程计参数更新工具 ===")
    
    # 显示可用的机器人类型
    param_dir = "src/wheeltec_robot_nav2/param/wheeltec_params/"
    if os.path.exists(param_dir):
        print("\n可用的机器人类型:")
        robot_types = []
        for f in sorted(os.listdir(param_dir)):
            if f.startswith('param_') and f.endswith('.yaml'):
                robot_type = f[6:-5]  # 去掉 'param_' 前缀和 '.yaml' 后缀
                robot_types.append(robot_type)
                print(f"  - {robot_type}")
    else:
        print("错误: 找不到参数目录")
        return
    
    # 获取用户输入
    print(f"\n请输入机器人类型 (如: mini_diff):")
    robot_type = input().strip()
    
    if robot_type not in robot_types:
        print(f"错误: 无效的机器人类型 '{robot_type}'")
        return
    
    print(f"\n当前机器人类型: {robot_type}")
    
    # 显示当前参数
    param_file = f"src/wheeltec_robot_nav2/param/wheeltec_params/param_{robot_type}.yaml"
    try:
        with open(param_file, 'r') as f:
            content = f.read()
            for line in content.split('\n'):
                if 'wheel_separation:' in line and not line.strip().startswith('#'):
                    current_separation = line.split(':')[1].strip().split()[0]
                    print(f"当前 wheel_separation: {current_separation}")
                elif 'wheel_radius:' in line and not line.strip().startswith('#'):
                    current_radius = line.split(':')[1].strip().split()[0]
                    print(f"当前 wheel_radius: {current_radius}")
    except:
        pass
    
    # 获取新参数
    print(f"\n请输入新的 wheel_radius (轮子半径，单位: 米):")
    try:
        wheel_radius = float(input().strip())
    except ValueError:
        print("错误: 请输入有效的数字")
        return
    
    print(f"请输入新的 wheel_separation (轮距，单位: 米):")
    try:
        wheel_separation = float(input().strip())
    except ValueError:
        print("错误: 请输入有效的数字")
        return
    
    # 确认更新
    print(f"\n即将更新参数:")
    print(f"  机器人类型: {robot_type}")
    print(f"  wheel_radius: {wheel_radius}")
    print(f"  wheel_separation: {wheel_separation}")
    print(f"\n确认更新? (y/N):")
    
    confirm = input().strip().lower()
    if confirm != 'y':
        print("取消更新")
        return
    
    # 执行更新
    if update_odometry_params(robot_type, wheel_radius, wheel_separation):
        print(f"\n✅ 参数更新成功!")
        print(f"\n下一步:")
        print(f"1. 重新编译: colcon build --packages-select wheeltec_nav2")
        print(f"2. 重新加载: source install/setup.bash") 
        print(f"3. 重新启动机器人")
    else:
        print(f"\n❌ 参数更新失败!")

if __name__ == '__main__':
    main()



























