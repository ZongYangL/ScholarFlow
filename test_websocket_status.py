#!/usr/bin/env python3
"""
测试WebSocket状态更新脚本
用于验证前端是否能正确接收和处理状态更新消息
"""

import asyncio
import json
import time

async def test_websocket_flow():
    """测试完整的WebSocket流程"""
    base_url = "http://localhost:8000"
    ws_url = "ws://localhost:8000"

    print("🚀 开始测试WebSocket流程...")

    # 1. 创建任务
    print("\n1. 创建测试任务...")
    task_data = {
        "task_input": "测试任务：验证WebSocket状态更新",
        "model": "gemini-3-pro-preview",
        "dry_run": True
    }

    try:
        response = requests.post(f"{base_url}/api/task/create", json=task_data)
        response.raise_for_status()
        task_info = response.json()
        task_id = task_info["task_id"]
        print(f"   ✅ 任务创建成功，ID: {task_id}")
    except Exception as e:
        print(f"   ❌ 创建任务失败: {e}")
        return

    # 2. 连接WebSocket
    print(f"\n2. 连接WebSocket...")
    websocket_uri = f"{ws_url}/ws/logs/{task_id}"

    try:
        async with websockets.connect(websocket_uri) as websocket:
            print(f"   ✅ WebSocket连接成功")

            # 3. 监听消息
            print(f"\n3. 监听WebSocket消息...")
            message_count = 0
            status_received = False

            # 设置超时时间（60秒）
            timeout = 60
            start_time = time.time()

            while time.time() - start_time < timeout:
                try:
                    # 等待消息，设置1秒超时
                    message = await asyncio.wait_for(websocket.recv(), timeout=1.0)
                    message_data = json.loads(message)
                    message_count += 1

                    print(f"\n📨 消息 #{message_count}:")
                    print(f"   类型: {message_data.get('type', 'unknown')}")

                    if message_data.get('type') == 'log':
                        agent = message_data.get('agent', 'Unknown')
                        action = message_data.get('action', '')
                        print(f"   👤 [{agent}] {action}")

                    elif message_data.get('type') == 'status':
                        status = message_data.get('status', 'unknown')
                        print(f"   🔄 状态更新: {status}")
                        status_received = True

                        if status == 'completed':
                            print("   🎉 任务完成！")
                            result = message_data.get('result', {})
                            if result:
                                print(f"   📊 结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
                            break
                        elif status == 'failed':
                            print("   ❌ 任务失败！")
                            error = message_data.get('error', '未知错误')
                            print(f"   💥 错误: {error}")
                            break

                except asyncio.TimeoutError:
                    # 检查任务状态
                    try:
                        status_response = requests.get(f"{base_url}/api/task/{task_id}/status")
                        if status_response.status_code == 200:
                            status_data = status_response.json()
                            print(f"   ⏰ 等待中... 当前状态: {status_data.get('status', 'unknown')}")
                        else:
                            print("   ⏰ 等待消息...")
                    except:
                        print("   ⏰ 等待消息...")

                except json.JSONDecodeError as e:
                    print(f"   ❌ JSON解析错误: {e}")

            # 检查结果
            if status_received:
                print(f"\n✅ 测试成功！共收到 {message_count} 条消息，包括状态更新")
            else:
                print(f"\n⚠️  测试可能有问题：收到 {message_count} 条消息，但没有状态更新")
                print("   请检查后端日志和前端控制台")

    except Exception as e:
        print(f"   ❌ WebSocket连接失败: {e}")

if __name__ == "__main__":
    print("WebSocket状态更新测试工具")
    print("=" * 50)

    # 检查依赖
    try:
        import websockets
        import requests
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请安装: pip install websockets requests")
        exit(1)

    # 运行测试
    asyncio.run(test_websocket_flow())

