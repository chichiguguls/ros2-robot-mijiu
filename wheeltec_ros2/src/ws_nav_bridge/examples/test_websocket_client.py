#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
WebSocket客户端测试脚本
用于测试与ROS2机器人的WebSocket通信
"""

import asyncio
import websockets
import json
import sys


async def test_navigation():
    """测试导航功能"""
    
    # 配置
    robot_id = "robot_001"  # 修改为你的机器人ID
    server = "ws://websocket.lovelyrobot.cn:8874"
    uri = f"{server}/websocket/{robot_id}"
    
    print(f"🔗 正在连接到 {uri}...")
    
    try:
        async with websockets.connect(uri, ping_interval=20, ping_timeout=10) as websocket:
            print(f"✅ 已连接到 {uri}")
            
            # 接收连接确认消息
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                print(f"📨 收到: {response}")
            except asyncio.TimeoutError:
                print("⚠️  未收到连接确认消息（超时）")
            
            # 菜单
            while True:
                print("\n" + "="*50)
                print("请选择操作：")
                print("1. 发送单点导航命令")
                print("2. 发送多点导航命令")
                print("3. 取消导航")
                print("4. 查询状态")
                print("5. 退出")
                print("="*50)
                
                choice = input("请输入选项 (1-5): ").strip()
                
                if choice == "1":
                    # 单点导航
                    x = float(input("请输入 X 坐标 (m): "))
                    y = float(input("请输入 Y 坐标 (m): "))
                    
                    nav_cmd = {
                        "type": "navigate",
                        "x": x,
                        "y": y,
                        "qw": 1.0
                    }
                    
                    await websocket.send(json.dumps(nav_cmd))
                    print(f"📤 已发送: {nav_cmd}")
                    
                    # 接收响应
                    await receive_responses(websocket, timeout=60.0)
                    
                elif choice == "2":
                    # 多点导航
                    num_points = int(input("请输入导航点数量: "))
                    waypoints = []
                    
                    for i in range(num_points):
                        print(f"\n第 {i+1} 个点:")
                        x = float(input("  X 坐标 (m): "))
                        y = float(input("  Y 坐标 (m): "))
                        waypoints.append({"x": x, "y": y, "qw": 1.0})
                    
                    nav_cmd = {
                        "type": "navigate",
                        "waypoints": waypoints
                    }
                    
                    await websocket.send(json.dumps(nav_cmd))
                    print(f"📤 已发送: {nav_cmd}")
                    
                    # 接收响应
                    await receive_responses(websocket, timeout=120.0)
                    
                elif choice == "3":
                    # 取消导航
                    cancel_cmd = {"type": "cancel"}
                    await websocket.send(json.dumps(cancel_cmd))
                    print(f"📤 已发送: {cancel_cmd}")
                    
                    # 接收响应
                    await receive_responses(websocket, timeout=5.0)
                    
                elif choice == "4":
                    # 查询状态
                    status_cmd = {"type": "status"}
                    await websocket.send(json.dumps(status_cmd))
                    print(f"📤 已发送: {status_cmd}")
                    
                    # 接收响应
                    await receive_responses(websocket, timeout=5.0)
                    
                elif choice == "5":
                    print("👋 退出...")
                    break
                else:
                    print("❌ 无效的选项，请重新选择")
                    
    except websockets.exceptions.WebSocketException as e:
        print(f"❌ WebSocket连接失败: {e}")
    except KeyboardInterrupt:
        print("\n👋 用户中断")
    except Exception as e:
        print(f"❌ 错误: {e}")


async def receive_responses(websocket, timeout=10.0):
    """接收WebSocket响应"""
    try:
        start_time = asyncio.get_event_loop().time()
        
        while True:
            # 计算剩余超时时间
            elapsed = asyncio.get_event_loop().time() - start_time
            remaining_timeout = timeout - elapsed
            
            if remaining_timeout <= 0:
                print("⏱️  接收超时")
                break
            
            try:
                response = await asyncio.wait_for(
                    websocket.recv(), 
                    timeout=min(remaining_timeout, 2.0)
                )
                print(f"📨 收到: {response}")
                
                # 解析响应
                try:
                    data = json.loads(response)
                    status = data.get('status', '')
                    
                    # 如果是终止状态，停止接收
                    if status in ['completed', 'failed', 'cancelled', 'idle']:
                        break
                        
                except json.JSONDecodeError:
                    pass
                    
            except asyncio.TimeoutError:
                # 继续等待
                continue
                
    except Exception as e:
        print(f"❌ 接收响应时出错: {e}")


async def quick_test():
    """快速测试 - 发送一个简单的导航命令"""
    robot_id = "robot_001"
    server = "ws://websocket.lovelyrobot.cn:8874"
    uri = f"{server}/websocket/{robot_id}"
    
    print(f"🔗 快速测试: 连接到 {uri}...")
    
    try:
        async with websockets.connect(uri) as websocket:
            print(f"✅ 已连接")
            
            # 发送测试导航命令
            nav_cmd = {
                "type": "navigate",
                "x": 1.0,
                "y": 2.0,
                "qw": 1.0
            }
            
            await websocket.send(json.dumps(nav_cmd))
            print(f"📤 已发送: {nav_cmd}")
            
            # 接收响应
            print("📨 等待响应...")
            await receive_responses(websocket, timeout=30.0)
            
            print("✅ 快速测试完成")
            
    except Exception as e:
        print(f"❌ 快速测试失败: {e}")


def main():
    """主函数"""
    print("=" * 60)
    print("WebSocket导航测试客户端")
    print("=" * 60)
    
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        # 快速测试模式
        asyncio.run(quick_test())
    else:
        # 交互模式
        asyncio.run(test_navigation())


if __name__ == "__main__":
    main()

