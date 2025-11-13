#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import os

def update_ultrasonic_config():
    """更新超声波配置文件"""
    config_path = os.path.expanduser("~/.wheeltec_ultrasonic_ports.json")
    
    # 新的配置
    new_config = {
        "front": "/dev/ttyCH343USB1",
        "back": "/dev/ttyCH343USB3"
    }
    
    print("🔧 更新超声波雷达端口配置")
    print("=" * 40)
    
    # 显示当前配置（如果存在）
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                old_config = json.load(f)
            print(f"📋 当前配置: {old_config}")
        except Exception as e:
            print(f"⚠️ 读取当前配置失败: {e}")
            old_config = {}
    else:
        print("📋 当前配置: 文件不存在")
        old_config = {}
    
    # 保存新配置
    try:
        with open(config_path, 'w') as f:
            json.dump(new_config, f, indent=2)
        print(f"✅ 新配置已保存: {new_config}")
        print(f"📁 配置文件路径: {config_path}")
    except Exception as e:
        print(f"❌ 保存配置失败: {e}")
        return False
    
    # 验证配置
    try:
        with open(config_path, 'r') as f:
            verify_config = json.load(f)
        if verify_config == new_config:
            print("✅ 配置验证成功")
        else:
            print("⚠️ 配置验证失败")
            return False
    except Exception as e:
        print(f"❌ 配置验证失败: {e}")
        return False
    
    print("\n🎯 配置更新完成！")
    print("前方传感器: /dev/ttyCH343USB1")
    print("后方传感器: /dev/ttyCH343USB3")
    
    return True

if __name__ == "__main__":
    success = update_ultrasonic_config()
    if success:
        print("\n💡 下次启动时将自动使用新配置:")
        print("ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py")
    else:
        print("\n❌ 配置更新失败，请手动检查")

