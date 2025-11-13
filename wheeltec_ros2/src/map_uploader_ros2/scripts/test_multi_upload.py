#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试脚本：用于测试HTTP多文件上传功能（PGM + YAML）
"""

import requests
import os
import sys
import tempfile


def create_test_pgm_file():
    """创建一个测试PGM文件"""
    test_content = b"P2\n# Test PGM file\n10 10\n255\n" + b"128 " * 100
    temp_file = tempfile.NamedTemporaryFile(suffix='.pgm', delete=False)
    temp_file.write(test_content)
    temp_file.close()
    return temp_file.name


def create_test_yaml_file():
    """创建一个测试YAML文件"""
    yaml_content = """image: test_map.pgm
mode: trinary
resolution: 0.05
origin: [-10, -10, 0]
negate: 0
occupied_thresh: 0.65
free_thresh: 0.196"""
    
    temp_file = tempfile.NamedTemporaryFile(suffix='.yaml', delete=False, mode='w')
    temp_file.write(yaml_content)
    temp_file.close()
    return temp_file.name


def test_multi_upload(server_url, robot_no, pgm_file_path=None, yaml_file_path=None):
    """
    测试多文件上传功能
    
    Args:
        server_url (str): 服务器URL
        robot_no (str): 机器人ID
        pgm_file_path (str): PGM文件路径，如果为None则创建测试文件
        yaml_file_path (str): YAML文件路径，如果为None则创建测试文件
    """
    
    cleanup_pgm = False
    cleanup_yaml = False
    
    # 如果没有指定PGM文件路径，创建测试文件
    if pgm_file_path is None:
        pgm_file_path = create_test_pgm_file()
        print(f"创建测试PGM文件: {pgm_file_path}")
        cleanup_pgm = True
    
    # 如果没有指定YAML文件路径，创建测试文件
    if yaml_file_path is None:
        yaml_file_path = create_test_yaml_file()
        print(f"创建测试YAML文件: {yaml_file_path}")
        cleanup_yaml = True
    
    try:
        # 检查PGM文件是否存在
        if not os.path.exists(pgm_file_path):
            print(f"错误：PGM文件不存在 {pgm_file_path}")
            return False
        
        # 检查YAML文件是否存在
        if not os.path.exists(yaml_file_path):
            print(f"错误：YAML文件不存在 {yaml_file_path}")
            return False
        
        print(f"测试上传PGM文件: {pgm_file_path}")
        print(f"测试上传YAML文件: {yaml_file_path}")
        print(f"服务器URL: {server_url}")
        print(f"机器人ID: {robot_no}")
        
        # 准备form-data - 同时上传PGM和YAML文件
        with open(pgm_file_path, 'rb') as pgm_file, open(yaml_file_path, 'rb') as yaml_file:
            files = {
                'file': (os.path.basename(pgm_file_path), pgm_file, 'image/x-portable-graymap'),
                'pgmFile': (os.path.basename(pgm_file_path), pgm_file, 'image/x-portable-graymap'),
                'yamlFile': (os.path.basename(yaml_file_path), yaml_file, 'application/x-yaml')
            }
            
            data = {
                'robotNo': robot_no
            }
            
            print("发送POST请求（多文件上传）...")
            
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
            print("✓ 多文件上传成功！")
            return True
        else:
            print("✗ 多文件上传失败！")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"网络请求异常: {str(e)}")
        return False
    except Exception as e:
        print(f"上传过程中发生异常: {str(e)}")
        return False
    finally:
        # 清理测试文件
        if cleanup_pgm and os.path.exists(pgm_file_path):
            try:
                os.remove(pgm_file_path)
                print(f"已清理测试PGM文件: {pgm_file_path}")
            except:
                pass
        
        if cleanup_yaml and os.path.exists(yaml_file_path):
            try:
                os.remove(yaml_file_path)
                print(f"已清理测试YAML文件: {yaml_file_path}")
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
        pgm_file_path = sys.argv[3]
    else:
        pgm_file_path = None
    
    if len(sys.argv) >= 5:
        yaml_file_path = sys.argv[4]
    else:
        yaml_file_path = None
    
    print("=== HTTP多文件上传测试 ===")
    print(f"使用方法: python3 {sys.argv[0]} [server_url] [robot_no] [pgm_file_path] [yaml_file_path]")
    print()
    
    success = test_multi_upload(server_url, robot_no, pgm_file_path, yaml_file_path)
    
    if success:
        print("\n✓ 测试通过")
        sys.exit(0)
    else:
        print("\n✗ 测试失败")
        sys.exit(1)


if __name__ == '__main__':
    main()



























