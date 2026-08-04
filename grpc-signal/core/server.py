"""服务端核心"""
import asyncio
from typing import Dict, Optional, Set
from concurrent import futures

import grpc

from generated import signal_pb2, signal_pb2_grpc
from core.base import SignalConfig, SignalMessage, ServerResponse
from core.handler import SignalHandler
from utils.logger import get_logger


class SessionManager:
    """管理所有客户端会话"""
    
    def __init__(self):
        self._queues: Dict[str, asyncio.Queue] = {}
    
    def add(self, session_id: str, queue: asyncio.Queue):
        self._queues[session_id] = queue
    
    def remove(self, session_id: str):
        self._queues.pop(session_id, None)
    
    def get_queue(self, session_id: str) -> Optional[asyncio.Queue]:
        return self._queues.get(session_id)
    
    def get_all_sessions(self) -> Set[str]:
        return set(self._queues.keys())


class SignalServerCore:
    """服务端核心"""
    
    def __init__(self, handler: SignalHandler, config: SignalConfig):
        self.handler = handler
        self.config = config
        self.sessions = SessionManager()
        self.logger = get_logger()
        self._server: Optional[grpc.aio.Server] = None
    
    async def start(self, port: int = 50051):
        """启动服务"""
        self._server = grpc.aio.server(
            futures.ThreadPoolExecutor(max_workers=10)
        )
        
        # 注册服务
        servicer = self._create_servicer()
        signal_pb2_grpc.add_SignalServiceServicer_to_server(servicer, self._server)
        
        self._server.add_insecure_port(f'[::]:{port}')
        await self._server.start()
        self.logger.info(f"Server started on port {port}")
    
    async def stop(self):
        """停止服务"""
        if self._server:
            await self._server.stop(5)
            self.logger.info("Server stopped")
    
    async def wait(self):
        """等待服务结束"""
        if self._server:
            await self._server.wait_for_termination()
    
    def _create_servicer(self):
        """创建 gRPC 服务实现"""
        core = self
        
        class Servicer(signal_pb2_grpc.SignalServiceServicer):
            
            async def ExchangeSignals(self, request_iterator, context):
                return await core._handle_bidirectional(request_iterator, context)
            
            async def SubscribeSignals(self, request, context):
                return await core._handle_subscribe(request, context)
            
            async def ReportSignals(self, request_iterator, context):
                return await core._handle_report(request_iterator, context)
        
        return Servicer()
    
    async def _handle_bidirectional(self, request_iterator, context):
        """处理双向流"""
        # 1. 获取 session_id
        session_id = None
        async for first_msg in request_iterator:
            session_id = first_msg.session_id
            break
        
        if not session_id:
            await context.abort(grpc.StatusCode.INVALID_ARGUMENT, "No session_id")
            return
        
        # 2. 创建消息队列
        queue = asyncio.Queue(maxsize=self.config.max_queue_size)
        self.sessions.add(session_id, queue)
        await self.handler.on_connect(session_id)
        
        self.logger.info(f"Session {session_id} started")
        
        try:
            # 3. 启动发送和接收任务
            send_task = asyncio.create_task(self._send_loop(queue, context))
            receive_task = asyncio.create_task(
                self._receive_loop(request_iterator, session_id)
            )
            
            # 4. 等待任一任务结束
            done, pending = await asyncio.wait(
                [send_task, receive_task],
                return_when=asyncio.FIRST_COMPLETED
            )
            
            # 5. 取消剩余任务
            for task in pending:
                task.cancel()
                
        finally:
            # 6. 清理
            self.sessions.remove(session_id)
            await self.handler.on_disconnect(session_id)
            self.logger.info(f"Session {session_id} ended")
    
    async def _send_loop(self, queue: asyncio.Queue, context):
        """发送消息给客户端"""
        try:
            while True:
                msg = await queue.get()
                if msg is None:
                    break
                await context.send(msg)
        except Exception as e:
            self.logger.debug(f"Send loop ended: {e}")
    
    async def _receive_loop(self, request_iterator, session_id: str):
        """接收客户端消息"""
        try:
            async for proto_msg in request_iterator:
                # 转换为内部消息
                msg = SignalMessage(
                    type=proto_msg.type,
                    value=proto_msg.value,
                    metadata=dict(proto_msg.metadata),
                    timestamp=proto_msg.timestamp
                )
                
                # 根据类型调用不同的处理器
                response = None
                if msg.type == "init":
                    response = await self.handler.on_init(session_id, msg)
                elif msg.type == "heartbeat":
                    response = await self.handler.on_heartbeat(session_id, msg)
                elif msg.type == "data":
                    response = await self.handler.on_data(session_id, msg)
                elif msg.type == "control":
                    response = await self.handler.on_control(session_id, msg)
                
                # 发送响应
                if response:
                    await self._send_response(session_id, response)
                    
        except Exception as e:
            self.logger.debug(f"Receive loop ended: {e}")
    
    async def _send_response(self, session_id: str, response: ServerResponse):
        """发送响应给指定客户端"""
        queue = self.sessions.get_queue(session_id)
        if not queue:
            return
        
        proto_msg = signal_pb2.ServerSignal(
            session_id=response.session_id or session_id,
            command=response.command,
            value=response.value,
            message=response.message,
            metadata=response.metadata
        )
        
        try:
            await asyncio.wait_for(queue.put(proto_msg), timeout=self.config.send_timeout)
        except asyncio.TimeoutError:
            self.logger.warning(f"Queue full for {session_id}")
    
    async def broadcast(self, response: ServerResponse, exclude: Optional[Set[str]] = None):
        """广播消息给所有客户端"""
        exclude = exclude or set()
        
        proto_msg = signal_pb2.ServerSignal(
            session_id=response.session_id or "server",
            command=response.command,
            value=response.value,
            message=response.message,
            metadata=response.metadata
        )
        
        for session_id in self.sessions.get_all_sessions():
            if session_id in exclude:
                continue
            queue = self.sessions.get_queue(session_id)
            if queue:
                try:
                    await asyncio.wait_for(queue.put(proto_msg), timeout=self.config.send_timeout)
                except asyncio.TimeoutError:
                    pass
    
    async def _handle_subscribe(self, request, context):
        """处理订阅（简化版）"""
        session_id = request.session_id
        queue = asyncio.Queue()
        self.sessions.add(session_id, queue)
        
        try:
            await context.send(signal_pb2.ServerSignal(
                session_id=session_id,
                command="subscribe_ack",
                message="Subscribed"
            ))
            
            while True:
                msg = await queue.get()
                if msg is None:
                    break
                await context.send(msg)
        finally:
            self.sessions.remove(session_id)
    
    async def _handle_report(self, request_iterator, context):
        """处理批量上报"""
        session_id = None
        count = 0
        
        async for msg in request_iterator:
            if session_id is None:
                session_id = msg.session_id
            count += 1
        
        return signal_pb2.ReportResponse(
            success=True,
            received_count=count,
            message=f"Received {count} signals"
        )