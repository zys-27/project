"""启动服务端"""
import asyncio
import sys
sys.path.append('..')

from core.server import SignalServerCore
from core.base import SignalConfig
from handlers.default import DefaultHandler


async def main():
    # 1. 创建处理器
    handler = DefaultHandler()
    
    # 2. 配置
    config = SignalConfig(session_id="server")
    
    # 3. 创建服务
    server = SignalServerCore(handler, config)
    
    try:
        await server.start(port=50051)
        print("Server running on port 50051")
        print("Press Ctrl+C to stop")
        await server.wait()
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        await server.stop()


if __name__ == "__main__":
    asyncio.run(main())