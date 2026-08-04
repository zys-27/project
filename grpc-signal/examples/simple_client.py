"""启动客户端"""
import asyncio
import random
import sys
sys.path.append('..')

from core.client import SignalClientCore
from core.base import SignalConfig, ServerResponse


def on_response(response: ServerResponse):
    """收到响应时调用"""
    print(f"[{response.command}] {response.message} (value: {response.value})")


def on_error(error: Exception):
    """出错时调用"""
    print(f"Error: {error}")


async def main():
    # 1. 配置
    config = SignalConfig(
        session_id=f"client-{random.randint(1000, 9999)}",
        server_address="localhost:50051"
    )
    
    # 2. 创建客户端
    client = SignalClientCore(
        config=config,
        on_response=on_response,
        on_error=on_error
    )
    
    # 3. 连接
    if not await client.connect():
        return
    
    try:
        print("Connected, sending signals...")
        
        # 4. 发送各种信号
        for i in range(5):
            await asyncio.sleep(0.5)
            
            # 发送数据
            await client.send_data(random.random() * 100)
            
            # 发送心跳
            if i % 2 == 0:
                await client.send_heartbeat()
            
            # 发送控制
            if i == 2:
                await client.send_control("reset", 1.0)
        
        print("Done")
        
    except KeyboardInterrupt:
        print("⏹ Stopping...")
    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())