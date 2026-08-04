"""基础数据类定义"""
from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from enum import Enum


class SignalType(str, Enum):
    """信号类型"""
    INIT = "init"
    HEARTBEAT = "heartbeat"
    DATA = "data"
    CONTROL = "control"


class Command(str, Enum):
    """服务端命令"""
    INIT_ACK = "init_ack"
    PONG = "pong"
    DATA_ACK = "data_ack"
    CONTROL_ACK = "control_ack"
    BROADCAST = "broadcast"


@dataclass
class SignalConfig:
    """配置类"""
    session_id: str
    server_address: str = "localhost:50051"
    max_queue_size: int = 1000
    send_timeout: float = 0.1
    heartbeat_interval: float = 5.0


@dataclass
class SignalMessage:
    """客户端信号消息"""
    type: str
    value: float = 0.0
    metadata: Dict[str, str] = field(default_factory=dict)
    timestamp: Optional[int] = None
    
    def to_proto(self, session_id: str):
        """转换为 protobuf 格式"""
        from generated import signal_pb2
        import time
        return signal_pb2.ClientSignal(
            session_id=session_id,
            timestamp=self.timestamp or int(time.time() * 1e9),
            type=self.type,
            value=self.value,
            metadata=self.metadata
        )


@dataclass
class ServerResponse:
    """服务端响应"""
    command: str
    value: float = 0.0
    message: str = ""
    metadata: Dict[str, str] = field(default_factory=dict)
    session_id: str = ""
    
    @classmethod
    def from_proto(cls, proto_msg):
        """从 protobuf 转换"""
        return cls(
            command=proto_msg.command,
            value=proto_msg.value,
            message=proto_msg.message,
            metadata=dict(proto_msg.metadata),
            session_id=proto_msg.session_id
        )