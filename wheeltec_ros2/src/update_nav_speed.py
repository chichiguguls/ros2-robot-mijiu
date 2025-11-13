#!/usr/bin/env python3
"""
导航速度参数修改工具
"""
import os
import sys

def update_nav_speed(linear_speed, angular_speed):
    """更新导航速度参数"""
    config_file = "src/wheeltec_robot_nav2/param/wheeltec_params/param_mini_diff.yaml"
    
    if not os.path.exists(config_file):
        print(f"❌ 配置文件不存在: {config_file}")
        return False
    
    # 读取文件
    with open(config_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 修改速度参数
    modified = False
    for i, line in enumerate(lines):
        if 'vx_max:' in line and not line.strip().startswith('#'):
            lines[i] = f"      vx_max: {linear_speed}       #目标最大前进速度（米/秒）\n"
            modified = True
            print(f"✅ 更新 vx_max: {linear_speed}")
        elif 'vx_min:' in line and not line.strip().startswith('#'):
            lines[i] = f"      vx_min: -{linear_speed}      #目标最大反向速度（米/秒）\n"
            modified = True
            print(f"✅ 更新 vx_min: -{linear_speed}")
        elif 'wz_max:' in line and not line.strip().startswith('#'):
            lines[i] = f"      wz_max: {angular_speed}       #最大旋转速度（弧度/秒）\n"
            modified = True
            print(f"✅ 更新 wz_max: {angular_speed}")
    
    if modified:
        # 写回文件
        with open(config_file, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print(f"✅ 配置文件已更新: {config_file}")
        return True
    else:
        print("❌ 未找到需要修改的参数")
        return False

def show_current_speed():
    """显示当前速度设置"""
    config_file = "src/wheeltec_robot_nav2/param/wheeltec_params/param_mini_diff.yaml"
    
    if not os.path.exists(config_file):
        print(f"❌ 配置文件不存在: {config_file}")
        return
    
    print("📊 当前导航速度设置:")
    with open(config_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            if ('vx_max:' in line or 'vx_min:' in line or 'wz_max:' in line) and not line.strip().startswith('#'):
                print(f"   第{line_num}行: {line.strip()}")

def main():
    print("🚗 导航速度参数修改工具")
    print("=" * 40)
    
    if len(sys.argv) == 1:
        # 显示当前设置和使用说明
        show_current_speed()
        print("\n使用方法:")
        print("python3 src/update_nav_speed.py <线速度> <角速度>")
        print("\n示例:")
        print("python3 src/update_nav_speed.py 0.3 1.5")
        print("  - 线速度: 0.3 m/s")
        print("  - 角速度: 1.5 rad/s (约86°/s)")
        
        print("\n常用设置:")
        print("慢速: python3 src/update_nav_speed.py 0.2 1.0")
        print("中速: python3 src/update_nav_speed.py 0.3 1.5") 
        print("快速: python3 src/update_nav_speed.py 0.5 2.0")
        return
    
    if len(sys.argv) != 3:
        print("❌ 参数错误")
        print("用法: python3 src/update_nav_speed.py <线速度> <角速度>")
        return
    
    try:
        linear_speed = float(sys.argv[1])
        angular_speed = float(sys.argv[2])
        
        if linear_speed <= 0 or angular_speed <= 0:
            print("❌ 速度必须大于0")
            return
        
        if linear_speed > 2.0:
            print("⚠️ 警告: 线速度过高，建议不超过2.0 m/s")
        
        if angular_speed > 5.0:
            print("⚠️ 警告: 角速度过高，建议不超过5.0 rad/s")
        
        print(f"🎯 设置导航速度:")
        print(f"   线速度: {linear_speed} m/s")
        print(f"   角速度: {angular_speed} rad/s ({angular_speed*57.3:.0f}°/s)")
        
        if update_nav_speed(linear_speed, angular_speed):
            print("\n🔄 修改生效步骤:")
            print("1. colcon build --packages-select wheeltec_nav2")
            print("2. source install/setup.bash")
            print("3. 重启导航节点")
        
    except ValueError:
        print("❌ 参数必须是数字")

if __name__ == '__main__':
    main()



























