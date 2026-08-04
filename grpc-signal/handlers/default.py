"""默认处理器实现"""
from typing import Optional

from core.handler import SignalHandler
from core.base import SignalMessage, ServerResponse, Command
from utils.logger import get_logger


class DefaultHandler(SignalHandler):
    """默认处理器"""
    
    def __init__(self):
        self.logger = get_logger()
        self.data_count = 0
    
    async def on_init(self, session_id: str, msg: SignalMessage) -> Optional[ServerResponse]:
        self.logger.info(f"Client {session_id} initialized")
        return ServerResponse(
            command=Command.INIT_ACK,
            message="Connection established",
            session_id=session_id
        )
    
    async def on_heartbeat(self, session_id: str, msg: SignalMessage) -> Optional[ServerResponse]:
        return ServerResponse(
            command=Command.PONG,
            value=msg.value,
            message="Heartbeat ACK",
            session_id=session_id
        )
    
    async def on_data(self, session_id: str, msg: SignalMessage) -> Optional[ServerResponse]:
        self.data_count += 1
        processed = msg.value * 2  # 简单处理：翻倍
        
        self.logger.info(f"Data from {session_id}: {msg.value} -> {processed}")
        
        return ServerResponse(
            command=Command.DATA_ACK,
            value=processed,
            message=f"Processed (count: {self.data_count})",
            session_id=session_id
        )
    
    async def on_control(self, session_id: str, msg: SignalMessage) -> Optional[ServerResponse]:
        cmd = msg.metadata.get("command", "unknown")
        self.logger.info(f"Control from {session_id}: {cmd}")
        
        return ServerResponse(
            command=Command.CONTROL_ACK,
            value=msg.value,
            message=f"Command '{cmd}' executed",
            session_id=session_id
        )
    
    async def on_connect(self, session_id: str):
        self.logger.info(f"Client {session_id} connected")
    
    async def on_disconnect(self, session_id: str):
        self.logger.info(f"Client {session_id} disconnected")