"""信号处理器基类"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any

from core.base import SignalMessage, ServerResponse


class SignalHandler(ABC):
    """信号处理器 - 你需要继承这个类来实现业务逻辑"""
    
    @abstractmethod
    async def on_init(self, session_id: str, msg: SignalMessage) -> Optional[ServerResponse]:
        """处理初始化"""
        pass
    
    @abstractmethod
    async def on_heartbeat(self, session_id: str, msg: SignalMessage) -> Optional[ServerResponse]:
        """处理心跳"""
        pass
    
    @abstractmethod
    async def on_data(self, session_id: str, msg: SignalMessage) -> Optional[ServerResponse]:
        """处理数据"""
        pass
    
    @abstractmethod
    async def on_control(self, session_id: str, msg: SignalMessage) -> Optional[ServerResponse]:
        """处理控制指令"""
        pass
    
    async def on_connect(self, session_id: str):
        """客户端连接时回调"""
        pass
    
    async def on_disconnect(self, session_id: str):
        """客户端断开时回调"""
        pass