#!/usr/bin/env python3
"""
地图上传工具依赖检查脚本
Map Uploader Dependencies Checker
"""

import sys
import subprocess

def check_and_install_dependencies():
    """检查并安装必要的依赖"""
    
    print("🔍 检查地图上传工具依赖...")
    print("=" * 50)
    
    # 必需的依赖列表
    required_packages = {
        'requests': 'requests',
        'watchdog': 'watchdog', 
        'PIL': 'pillow'
    }
    
    missing_packages = []
    installed_packages = []
    
    # 检查每个依赖
    for import_name, package_name in required_packages.items():
        try:
            __import__(import_name)
            print(f"✅ {package_name} - 已安装")
            installed_packages.append(package_name)
        except ImportError:
            print(f"❌ {package_name} - 未安装")
            missing_packages.append(package_name)
    
    print("=" * 50)
    print(f"📊 依赖检查结果: {len(installed_packages)}/{len(required_packages)} 已安装")
    
    if missing_packages:
        print(f"⚠️ 缺少依赖: {', '.join(missing_packages)}")
        print("")
        print("🔧 安装缺少的依赖:")
        print("=" * 30)
        
        # 提供多种安装方式
        pip_cmd = f"pip3 install {' '.join(missing_packages)}"
        user_pip_cmd = f"pip3 install --user {' '.join(missing_packages)}"
        
        print("方法1 - 使用pip3 (推荐):")
        print(f"  {pip_cmd}")
        print("")
        print("方法2 - 用户安装 (如果权限不足):")
        print(f"  {user_pip_cmd}")
        print("")
        print("方法3 - 使用系统包管理器:")
        
        # 系统包名称映射
        system_packages = {
            'requests': 'python3-requests',
            'watchdog': 'python3-watchdog',
            'pillow': 'python3-pil'
        }
        
        system_pkgs = [system_packages.get(pkg, f'python3-{pkg}') for pkg in missing_packages]
        apt_cmd = f"sudo apt-get install {' '.join(system_pkgs)}"
        print(f"  {apt_cmd}")
        print("")
        
        # 询问是否自动安装
        try:
            choice = input("是否自动安装缺少的依赖? (y/n): ").lower().strip()
            if choice == 'y' or choice == 'yes':
                print("🚀 正在安装依赖...")
                try:
                    # 尝试使用pip3安装
                    subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing_packages)
                    print("✅ 依赖安装成功!")
                    return True
                except subprocess.CalledProcessError:
                    print("⚠️ pip安装失败，请手动安装依赖")
                    return False
            else:
                print("请手动安装上述依赖后重新运行")
                return False
        except KeyboardInterrupt:
            print("\n操作被取消")
            return False
    else:
        print("🎉 所有依赖都已正确安装!")
        print("")
        print("✅ 您现在可以启动地图上传服务:")
        print("   ros2 launch map_uploader_ros2 simple_map_uploader.launch.py")
        return True

def test_functionality():
    """测试功能是否正常"""
    print("")
    print("🧪 测试功能...")
    print("=" * 30)
    
    try:
        import requests
        print("✅ requests - 网络请求功能正常")
    except Exception as e:
        print(f"❌ requests - 测试失败: {e}")
    
    try:
        from watchdog.observers import Observer
        from watchdog.events import FileSystemEventHandler
        print("✅ watchdog - 文件监控功能正常")
    except Exception as e:
        print(f"❌ watchdog - 测试失败: {e}")
    
    try:
        from PIL import Image
        print("✅ PIL - 图像处理功能正常")
    except Exception as e:
        print(f"❌ PIL - 测试失败: {e}")

if __name__ == '__main__':
    print("🗺️ 地图上传工具依赖检查器")
    print("Map Uploader Dependencies Checker")
    print("")
    
    # 检查并安装依赖
    success = check_and_install_dependencies()
    
    if success:
        # 测试功能
        test_functionality()
        
        print("")
        print("🎯 下一步操作:")
        print("1. 启动地图上传服务:")
        print("   ros2 launch map_uploader_ros2 simple_map_uploader.launch.py")
        print("")
        print("2. 手动触发上传测试:")
        print("   ros2 service call /upload_map std_srvs/srv/Trigger")
        print("")
        print("3. 查看上传状态:")
        print("   ros2 topic echo /map_upload_status")
    else:
        print("")
        print("❌ 请解决依赖问题后重新运行此脚本")
        sys.exit(1)









