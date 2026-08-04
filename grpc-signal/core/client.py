"""客户端核心"""
import asyncio
from typing import Optional, Callable, Dict, List

import grpc

from generated import signal_pb2, signal_pb2_grpc
from core.base import SignalConfig, SignalMessage, ServerResponse
from utils.logger import get_logger


class SignalClientCore:
    """客户端核心"""
    
    def __init__(
        self,
        config: SignalConfig,
        on_response: Optional[Callable[[ServerResponse], None]] = None,
        on_error: Optional[Callable[[Exception], None]] = None
    ):
        self.config = config
        self.on_response = on_response
        self.on_error = on_error
        self.logger = get_logger()
        
        self._channel: Optional[grpc.aio.Channel] = None
        self._stub: Optional[signal_pb2_grpc.SignalServiceStub] = None
        self._stream: Optional[grpc.aio.Stream] = None
        self._running = False
        self._tasks: List[asyncio.Task] = []
    
    async def connect(self) -> bool:
        """连接服务端"""
        try:
            self._channel = grpc.aio.insecure_channel(self.config.server_address)
            self._stub = signal_pb2_grpc.SignalServiceStub(self._channel)
            self._stream = self._stub.ExchangeSignals()
            
            # 发送初始化消息
            init_msg = SignalMessage(type="init").to_proto(self.config.session_id)
            await self._stream.write(init_msg)
            
            self._running = True
            
            # 启动接收
            recv_task = asyncio.create_task(self._receive_loop())
            self._tasks.append(recv_task)
            
            self.logger.info(f"🔗 Connected to {self.config.server_address}")
            return True
            
        except Exception as e:
            self.logger.error(f"Connection failed: {e}")
            if self.on_error:
                self.on_error(e)
            return False
    
    async def _receive_loop(self):
        """接收消息循环"""
        try:
            async for proto_msg in self._stream:
                response = ServerResponse.from_proto(proto_msg)
                if self.on_response:
                    self.on_response(response)
        except grpc.RpcError as e:
            if e.code() != grpc.StatusCode.CANCELLED:
                self.logger.error(f"Receive error: {e}")
                if self.on_error:
                    self.on_error(e)
        except asyncio.CancelledError:
            pass
        finally:
            self._running = False
    
    async def send(self, signal_type: str, value: float = 0.0, metadata: Dict[str, str] = None) -> bool:
        """发送信号"""
        if not self._running or not self._stream:
            self.logger.warning("Not connected")
            return False
        
        try:
            msg = SignalMessage(
                type=signal_type,
                value=value,
                metadata=metadata or {}
            ).to_proto(self.config.session_id)
            await self._stream.write(msg)
            return True
        except Exception as e:
            self.logger.error(f"Send error: {e}")
            if self.on_error:
                self.on_error(e)
            return False
    
    async def send_data(self, value: float) -> bool:
        """发送数据"""
        return await self.send("data", value)
    
    async def send_heartbeat(self) -> bool:
        """发送心跳"""
        return await self.send("heartbeat", 0.0)
    
    async def send_control(self, command: str, value: float = 0.0) -> bool:
        """发送控制指令"""
        return await self.send("control", value, {"command": command})
    
    async def disconnect(self):
        """断开连接"""
        self._running = False
        
        for task in self._tasks:
            task.cancel()
        
        if self._stream:
            try:
                await self._stream.done_writing()
            except:
                pass
        
        if self._channel:
            await self._channel.close()
        
        self._tasks.clear()
        self.logger.info("🔌 Disconnected")