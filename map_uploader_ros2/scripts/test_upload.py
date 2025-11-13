#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试脚本：用于测试HTTP上传功能
"""

import requests
import os
import sys
import tempfile


def create_test_file():
    """创建一个测试文件"""
    test_content = b"P2\n# Test PGM file\n10 10\n255\n" + b"128 " * 100
    temp_file = tempfile.NamedTemporaryFile(suffix='.pgm', delete=False)
    temp_file.write(test_content)
    temp_file.close()
    return temp_file.name


def test_upload(server_url, robot_no, pgm_file_path=None, yaml_file_path=None):
    """
    测试上传功能
    
    Args:
        server_url (str): 服务器URL
        robot_no (str): 机器人ID
        pgm_file_path (str): PGM文件路径，如果为None则创建测试文件
        yaml_file_path (str): YAML文件路径，如果为None则创建测试文件
    """
    
    # 如果没有指定文件路径，创建测试文件
    if file_path is None:
        file_path = create_test_file()
        print(f"创建测试文件: {file_path}")
        cleanup_test_file = True
    else:
        cleanup_test_file = False
    
    try:
        # 检查文件是否存在
        if not os.path.exists(file_path):
            print(f"错误：文件不存在 {file_path}")
            return False
        
        print(f"测试上传文件: {file_path}")
        print(f"服务器URL: {server_url}")
        print(f"机器人ID: {robot_no}")
        
        # 准备form-data
        with open(file_path, 'rb') as f:
            files = {
                'file': ('test_map.pgm', f, 'image/x-portable-graymap')
            }
            
            data = {
                'robotNo': robot_no
            }
            
            print("发送POST请求...")
            
            # 发送POST请求
            response = requests.post(
                server_url,
                files=files,
                data=data,
                timeout=30
            )
        
        # 检查响应
        print(f"响应状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            print("✓ 上传成功！")
            return True
        else:
            print("✗ 上传失败！")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"网络请求异常: {str(e)}")
        return False
    except Exception as e:
        print(f"上传过程中发生异常: {str(e)}")
        return False
    finally:
        # 清理测试文件
        if cleanup_test_file and os.path.exists(file_path):
            try:
                os.remove(file_path)
                print(f"已清理测试文件: {file_path}")
            except:
                pass


def main():
    """主函数"""
    
    # 默认参数
    default_server_url = 'http://192.168.1.7:8877/rob/robController/convertPgmToPng'
    default_robot_no = '29'
    
    # 解析命令行参数
    if len(sys.argv) >= 2:
        server_url = sys.argv[1]
    else:
        server_url = default_server_url
    
    if len(sys.argv) >= 3:
        robot_no = sys.argv[2]
    else:
        robot_no = default_robot_no
    
    if len(sys.argv) >= 4:
        file_path = sys.argv[3]
    else:
        file_path = None
    
    print("=== HTTP上传测试 ===")
    print(f"使用方法: python3 {sys.argv[0]} [server_url] [robot_no] [file_path]")
    print()
    
    success = test_upload(server_url, robot_no, file_path)
    
    if success:
        print("\n✓ 测试通过")
        sys.exit(0)
    else:
        print("\n✗ 测试失败")
        sys.exit(1)


if __name__ == '__main__':
    main()
