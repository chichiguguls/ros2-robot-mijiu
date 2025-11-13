#!/usr/bin/env python3
"""
查找轮子参数配置的工具
帮助定位在哪里配置轮子直径/半径参数
"""
import os
import re
import yaml

def search_wheel_parameters():
    """
    搜索项目中的轮子参数配置
    """
    print("🔍 搜索轮子参数配置...")
    print("=" * 50)
    
    # 搜索关键词
    keywords = [
        'wheel_radius', 'wheel_diameter', 'wheel_separation',
        'encoder_resolution', 'ticks_per_revolution',
        'wheel_base', 'track_width', 'axle_length'
    ]
    
    # 搜索的文件类型
    file_patterns = ['*.yaml', '*.launch.py', '*.py', '*.urdf', '*.xacro']
    
    found_files = {}
    
    # 遍历src目录
    for root, dirs, files in os.walk('src'):
        for file in files:
            if any(file.endswith(pattern.replace('*', '')) for pattern in file_patterns):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        
                        # 检查是否包含关键词
                        found_keywords = []
                        for keyword in keywords:
                            if keyword in content:
                                found_keywords.append(keyword)
                        
                        if found_keywords:
                            found_files[file_path] = found_keywords
                            
                except Exception as e:
                    continue
    
    # 显示结果
    if found_files:
        print("📁 找到包含轮子参数的文件:")
        for file_path, keywords in found_files.items():
            print(f"\n📄 {file_path}")
            print(f"   关键词: {', '.join(keywords)}")
            
            # 尝试提取具体参数值
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    for i, line in enumerate(lines):
                        for keyword in keywords:
                            if keyword in line and ':' in line:
                                print(f"   第{i+1}行: {line.strip()}")
            except:
                pass
    else:
        print("❌ 没有找到明显的轮子参数配置文件")
        
    print(f"\n🔍 检查机器人节点参数...")
    check_robot_node_params()
    
    print(f"\n💡 可能的参数位置:")
    print(f"1. 机器人驱动节点的参数文件")
    print(f"2. URDF/XACRO机器人描述文件")
    print(f"3. 里程计发布节点的配置")
    print(f"4. 底盘控制器的固件参数")

def check_robot_node_params():
    """
    检查机器人节点的参数
    """
    # 检查base_serial.launch.py中的参数
    launch_file = 'src/turn_on_wheeltec_robot/launch/base_serial.launch.py'
    if os.path.exists(launch_file):
        print(f"\n📋 {launch_file} 中的参数:")
        with open(launch_file, 'r') as f:
            content = f.read()
            # 提取参数字典
            if 'parameters' in content:
                start = content.find('parameters')
                end = content.find('}]', start)
                if start != -1 and end != -1:
                    params_section = content[start:end]
                    print(f"   {params_section}")
    
    # 检查可能的缩放因子
    scale_keywords = ['odom_x_scale', 'odom_y_scale', 'odom_z_scale']
    print(f"\n📐 里程计缩放因子:")
    if os.path.exists(launch_file):
        with open(launch_file, 'r') as f:
            content = f.read()
            for keyword in scale_keywords:
                if keyword in content:
                    # 提取值
                    pattern = f"'{keyword}':\s*([0-9.]+)"
                    match = re.search(pattern, content)
                    if match:
                        value = match.group(1)
                        print(f"   {keyword}: {value}")

def estimate_current_wheel_radius():
    """
    估算当前配置的轮子半径
    """
    print(f"\n🔢 估算当前轮子半径:")
    
    # 如果里程计显示距离 vs 实际距离有比例关系
    print(f"根据里程计误差估算:")
    print(f"当前配置半径 = 实际半径 × (里程计显示距离 / 实际测量距离)")
    print(f"")
    print(f"例如:")
    print(f"- 实际轮子半径: 0.09m (18cm直径)")
    print(f"- 里程计显示3.0m，实际只有2.7m")
    print(f"- 当前配置半径 ≈ 0.09 × (3.0/2.7) ≈ 0.10m")
    print(f"- 说明配置的半径比实际大了")

def main():
    search_wheel_parameters()
    estimate_current_wheel_radius()
    
    print(f"\n🛠️ 下一步操作建议:")
    print(f"1. 运行里程计监控: python3 src/monitor_odometry.py")
    print(f"2. 让小车前进实际测量的距离(如1米)")
    print(f"3. 对比里程计显示距离与实际距离")
    print(f"4. 计算需要的校正系数")
    print(f"5. 修改相应的参数文件")

if __name__ == '__main__':
    main()



























