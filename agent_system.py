from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
import json
from queue import Queue
import threading
from uuid import uuid4


# ============================================================================
# 1. CORE ABSTRACTIONS (Các trừu tượng cơ bản)
# ============================================================================

class MessageType(Enum):
    """Định nghĩa các loại tin nhắn giữa agent"""
    REQUEST = "request"
    RESPONSE = "response"
    EVENT = "event"
    ERROR = "error"
    NOTIFICATION = "notification"


@dataclass
class Message:
    """Cấu trúc tin nhắn giữa các agent"""
    id: str = field(default_factory=lambda: str(uuid4()))
    sender_id: str = ""
    receiver_id: str = ""
    message_type: MessageType = MessageType.REQUEST
    content: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    priority: int = 0  # 0 = thấp, 10 = cao
    
    def __repr__(self) -> str:
        return (f"Message(from={self.sender_id}, to={self.receiver_id}, "
                f"type={self.message_type.value}, priority={self.priority})")


class AgentState(Enum):
    """Trạng thái của agent"""
    IDLE = "idle"
    BUSY = "busy"
    WAITING = "waiting"
    ERROR = "error"
    STOPPED = "stopped"


class BaseAgent(ABC):
    """
    Abstract Base Class cho tất cả các Agent
    Định nghĩa giao diện chung cho tất cả agent
    """
    
    def __init__(self, agent_id: str, agent_name: str):
        """
        Args:
            agent_id: ID duy nhất của agent
            agent_name: Tên mô tả của agent
        """
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.state = AgentState.IDLE
        self.message_queue: Queue = Queue()
        self.message_history: List[Message] = []
        self.capabilities: List[str] = []
        self._lock = threading.Lock()
        
    @abstractmethod
    def process_message(self, message: Message) -> Optional[Message]:
        """
        Xử lý tin nhắn nhận được
        
        Args:
            message: Tin nhắn cần xử lý
            
        Returns:
            Tin nhắn phản hồi (nếu có)
        """
        pass
    
    @abstractmethod
    def get_capabilities(self) -> List[str]:
        """Trả về danh sách khả năng của agent"""
        pass
    
    def send_message(self, message: Message) -> None:
        """
        Gửi tin nhắn
        
        Args:
            message: Tin nhắn gửi đi
        """
        message.sender_id = self.agent_id
        self.message_history.append(message)
        
    def receive_message(self, message: Message) -> None:
        """
        Nhận tin nhắn
        
        Args:
            message: Tin nhắn nhận được
        """
        with self._lock:
            self.message_queue.put(message)
    
    def get_state(self) -> AgentState:
        """Lấy trạng thái hiện tại của agent"""
        return self.state
    
    def set_state(self, new_state: AgentState) -> None:
        """Cập nhật trạng thái của agent"""
        with self._lock:
            self.state = new_state
    
    def __repr__(self) -> str:
        return f"{self.agent_name}(id={self.agent_id}, state={self.state.value})"


# ============================================================================
# 2. MESSAGE BUS / EVENT SYSTEM (Hệ thống truyền thông)
# ============================================================================

class MessageBroker:
    """
    Trung tâm giao tiếp giữa các agent
    Chịu trách nhiệm định tuyến tin nhắn
    """
    
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.message_log: List[Message] = []
        self._lock = threading.Lock()
    
    def register_agent(self, agent: BaseAgent) -> None:
        """Đăng ký một agent vào hệ thống"""
        with self._lock:
            self.agents[agent.agent_id] = agent
            print(f"✓ Đã đăng ký: {agent}")
    
    def unregister_agent(self, agent_id: str) -> None:
        """Hủy đăng ký một agent"""
        with self._lock:
            if agent_id in self.agents:
                del self.agents[agent_id]
                print(f"✓ Đã hủy đăng ký agent: {agent_id}")
    
    def send_message(self, message: Message) -> bool:
        """
        Gửi tin nhắn đến agent nhận
        
        Args:
            message: Tin nhắn gửi
            
        Returns:
            True nếu thành công, False nếu agent không tồn tại
        """
        self.message_log.append(message)
        
        if message.receiver_id not in self.agents:
            print(f"✗ Agent {message.receiver_id} không tồn tại")
            return False
        
        receiver = self.agents[message.receiver_id]
        receiver.receive_message(message)
        print(f"→ {message.sender_id} → {message.receiver_id}: {message.message_type.value}")

        if message.message_type != MessageType.RESPONSE:
            response = receiver.process_message(message)
            if response is not None:
                response.receiver_id = message.sender_id
                self.message_log.append(response)
                sender = self.agents.get(response.receiver_id)
                if sender is not None:
                    sender.receive_message(response)
                    print(f"← {response.sender_id} ← {response.receiver_id}: {response.message_type.value}")
                else:
                    print(f"✗ Không thể chuyển phản hồi đến agent {response.receiver_id}")
        
        return True
    
    def broadcast_message(self, message: Message, exclude_agent_id: Optional[str] = None) -> None:
        """
        Gửi tin nhắn đến tất cả agent (trừ chính nó)
        
        Args:
            message: Tin nhắn gửi
            exclude_agent_id: ID agent muốn loại trừ
        """
        for agent_id, agent in self.agents.items():
            if exclude_agent_id and agent_id == exclude_agent_id:
                continue
            message.receiver_id = agent_id
            self.send_message(message)
    
    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """Lấy agent theo ID"""
        return self.agents.get(agent_id)
    
    def get_agents_by_capability(self, capability: str) -> List[BaseAgent]:
        """Lấy danh sách agent có khả năng cụ thể"""
        return [
            agent for agent in self.agents.values()
            if capability in agent.capabilities
        ]


# ============================================================================
# 3. CONCRETE AGENTS (Các Agent cụ thể)
# ============================================================================

class InventoryAgent(BaseAgent):
    """Agent quản lý kho hàng"""
    
    def __init__(self, agent_id: str = "inventory_agent"):
        super().__init__(agent_id, "Inventory Manager")
        self.inventory: Dict[str, int] = {
            "product_001": 50,
            "product_002": 30,
            "product_003": 0,
        }
        self.capabilities = ["check_stock", "reserve_stock", "update_stock"]
    
    def process_message(self, message: Message) -> Optional[Message]:
        """Xử lý yêu cầu kiểm tra hoặc cập nhật kho"""
        self.set_state(AgentState.BUSY)
        
        try:
            action = message.content.get("action")
            
            if action == "check_stock":
                product_id = message.content.get("product_id")
                stock = self.inventory.get(product_id, 0)
                
                return Message(
                    sender_id=self.agent_id,
                    receiver_id=message.sender_id,
                    message_type=MessageType.RESPONSE,
                    content={
                        "status": "success",
                        "product_id": product_id,
                        "quantity": stock,
                        "available": stock > 0
                    }
                )
            
            elif action == "reserve_stock":
                product_id = message.content.get("product_id")
                quantity = message.content.get("quantity", 1)
                
                if product_id in self.inventory and self.inventory[product_id] >= quantity:
                    self.inventory[product_id] -= quantity
                    return Message(
                        sender_id=self.agent_id,
                        receiver_id=message.sender_id,
                        message_type=MessageType.RESPONSE,
                        content={
                            "status": "success",
                            "message": f"Đã dự trữ {quantity} sản phẩm",
                            "remaining": self.inventory[product_id]
                        }
                    )
                else:
                    return Message(
                        sender_id=self.agent_id,
                        receiver_id=message.sender_id,
                        message_type=MessageType.RESPONSE,
                        content={
                            "status": "failed",
                            "message": "Không đủ hàng trong kho"
                        }
                    )
        
        except Exception as e:
            self.set_state(AgentState.ERROR)
            return Message(
                sender_id=self.agent_id,
                receiver_id=message.sender_id,
                message_type=MessageType.ERROR,
                content={"error": str(e)}
            )
        finally:
            self.set_state(AgentState.IDLE)
    
    def get_capabilities(self) -> List[str]:
        return self.capabilities


class PaymentAgent(BaseAgent):
    """Agent xử lý thanh toán"""
    
    def __init__(self, agent_id: str = "payment_agent"):
        super().__init__(agent_id, "Payment Processor")
        self.processed_payments: Dict[str, Dict] = {}
        self.capabilities = ["process_payment", "refund", "get_payment_status"]
    
    def process_message(self, message: Message) -> Optional[Message]:
        """Xử lý yêu cầu thanh toán"""
        self.set_state(AgentState.BUSY)
        
        try:
            action = message.content.get("action")
            
            if action == "process_payment":
                order_id = message.content.get("order_id")
                amount = message.content.get("amount")
                
                # Mô phỏng xử lý thanh toán
                payment_id = f"PAY_{order_id}_{uuid4().hex[:6]}"
                self.processed_payments[payment_id] = {
                    "order_id": order_id,
                    "amount": amount,
                    "status": "completed",
                    "timestamp": datetime.now()
                }
                
                return Message(
                    sender_id=self.agent_id,
                    receiver_id=message.sender_id,
                    message_type=MessageType.RESPONSE,
                    content={
                        "status": "success",
                        "payment_id": payment_id,
                        "order_id": order_id,
                        "amount": amount,
                        "message": "Thanh toán thành công"
                    }
                )
            
            elif action == "get_payment_status":
                payment_id = message.content.get("payment_id")
                payment = self.processed_payments.get(payment_id)
                
                if payment:
                    return Message(
                        sender_id=self.agent_id,
                        receiver_id=message.sender_id,
                        message_type=MessageType.RESPONSE,
                        content={
                            "status": "success",
                            "payment_info": payment
                        }
                    )
                else:
                    return Message(
                        sender_id=self.agent_id,
                        receiver_id=message.sender_id,
                        message_type=MessageType.RESPONSE,
                        content={
                            "status": "failed",
                            "message": "Thanh toán không tìm thấy"
                        }
                    )
        
        except Exception as e:
            self.set_state(AgentState.ERROR)
            return Message(
                sender_id=self.agent_id,
                receiver_id=message.sender_id,
                message_type=MessageType.ERROR,
                content={"error": str(e)}
            )
        finally:
            self.set_state(AgentState.IDLE)
    
    def get_capabilities(self) -> List[str]:
        return self.capabilities


class ShippingAgent(BaseAgent):
    """Agent quản lý vận chuyển"""
    
    def __init__(self, agent_id: str = "shipping_agent"):
        super().__init__(agent_id, "Shipping Manager")
        self.shipments: Dict[str, Dict] = {}
        self.capabilities = ["create_shipment", "track_shipment", "update_shipment"]
    
    def process_message(self, message: Message) -> Optional[Message]:
        """Xử lý yêu cầu vận chuyển"""
        self.set_state(AgentState.BUSY)
        
        try:
            action = message.content.get("action")
            
            if action == "create_shipment":
                order_id = message.content.get("order_id")
                address = message.content.get("address")
                
                shipment_id = f"SHIP_{order_id}_{uuid4().hex[:6]}"
                self.shipments[shipment_id] = {
                    "order_id": order_id,
                    "address": address,
                    "status": "pending",
                    "created_at": datetime.now()
                }
                
                return Message(
                    sender_id=self.agent_id,
                    receiver_id=message.sender_id,
                    message_type=MessageType.RESPONSE,
                    content={
                        "status": "success",
                        "shipment_id": shipment_id,
                        "message": "Đơn vận chuyển đã được tạo"
                    }
                )
            
            elif action == "track_shipment":
                shipment_id = message.content.get("shipment_id")
                shipment = self.shipments.get(shipment_id)
                
                if shipment:
                    return Message(
                        sender_id=self.agent_id,
                        receiver_id=message.sender_id,
                        message_type=MessageType.RESPONSE,
                        content={
                            "status": "success",
                            "shipment_info": shipment
                        }
                    )
                else:
                    return Message(
                        sender_id=self.agent_id,
                        receiver_id=message.sender_id,
                        message_type=MessageType.RESPONSE,
                        content={
                            "status": "failed",
                            "message": "Đơn vận chuyển không tìm thấy"
                        }
                    )
        
        except Exception as e:
            self.set_state(AgentState.ERROR)
            return Message(
                sender_id=self.agent_id,
                receiver_id=message.sender_id,
                message_type=MessageType.ERROR,
                content={"error": str(e)}
            )
        finally:
            self.set_state(AgentState.IDLE)
    
    def get_capabilities(self) -> List[str]:
        return self.capabilities


# ============================================================================
# 4. ORCHESTRATOR / COORDINATOR (Bộ phối hợp)
# ============================================================================

class OrderProcessingOrchestrator(BaseAgent):
    """
    Agent phối hợp quá trình xử lý đơn hàng
    Điều phối các agent khác theo luồng xử lý
    """
    
    def __init__(self, broker: MessageBroker):
        super().__init__("orchestrator", "Order Processing Orchestrator")
        self.broker = broker
        self.capabilities = ["process_order"]
        self.processed_orders: Dict[str, Dict] = {}
    
    def process_order(self, order_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Xử lý đơn hàng theo từng bước
        
        Args:
            order_data: Thông tin đơn hàng
            
        Returns:
            Kết quả xử lý
        """
        order_id = order_data.get("order_id")
        print(f"\n{'='*60}")
        print(f"🔄 Bắt đầu xử lý đơn hàng: {order_id}")
        print(f"{'='*60}")
        
        result = {
            "order_id": order_id,
            "steps": []
        }
        
        # Bước 1: Kiểm tra kho
        print("\n[1/4] Kiểm tra kho hàng...")
        inventory_agent_id = self.broker.get_agents_by_capability("check_stock")[0].agent_id
        
        stock_msg = Message(
            sender_id=self.agent_id,
            receiver_id=inventory_agent_id,
            message_type=MessageType.REQUEST,
            content={
                "action": "check_stock",
                "product_id": order_data.get("product_id")
            }
        )
        self.broker.send_message(stock_msg)
        response = self._wait_response(inventory_agent_id, timeout=5)
        
        if not response or not response.content.get("available"):
            result["steps"].append({
                "step": "check_stock",
                "status": "failed",
                "message": "Sản phẩm không có sẵn"
            })
            print("   ✗ Sản phẩm không có sẵn")
            return result
        
        result["steps"].append({
            "step": "check_stock",
            "status": "success",
            "quantity": response.content.get("quantity")
        })
        print("   ✓ Sản phẩm có sẵn")
        
        # Bước 2: Dự trữ sản phẩm
        print("\n[2/4] Dự trữ sản phẩm...")
        reserve_msg = Message(
            sender_id=self.agent_id,
            receiver_id=inventory_agent_id,
            message_type=MessageType.REQUEST,
            content={
                "action": "reserve_stock",
                "product_id": order_data.get("product_id"),
                "quantity": order_data.get("quantity", 1)
            }
        )
        self.broker.send_message(reserve_msg)
        response = self._wait_response(inventory_agent_id, timeout=5)
        
        if response and response.content.get("status") == "success":
            result["steps"].append({
                "step": "reserve_stock",
                "status": "success"
            })
            print("   ✓ Dự trữ thành công")
        else:
            result["steps"].append({
                "step": "reserve_stock",
                "status": "failed"
            })
            print("   ✗ Dự trữ thất bại")
            return result
        
        # Bước 3: Xử lý thanh toán
        print("\n[3/4] Xử lý thanh toán...")
        payment_agent_id = self.broker.get_agents_by_capability("process_payment")[0].agent_id
        
        payment_msg = Message(
            sender_id=self.agent_id,
            receiver_id=payment_agent_id,
            message_type=MessageType.REQUEST,
            content={
                "action": "process_payment",
                "order_id": order_id,
                "amount": order_data.get("amount")
            }
        )
        self.broker.send_message(payment_msg)
        response = self._wait_response(payment_agent_id, timeout=5)
        
        if response and response.content.get("status") == "success":
            payment_id = response.content.get("payment_id")
            result["steps"].append({
                "step": "process_payment",
                "status": "success",
                "payment_id": payment_id
            })
            print(f"   ✓ Thanh toán thành công (ID: {payment_id})")
        else:
            result["steps"].append({
                "step": "process_payment",
                "status": "failed"
            })
            print("   ✗ Thanh toán thất bại")
            return result
        
        # Bước 4: Tạo đơn vận chuyển
        print("\n[4/4] Tạo đơn vận chuyển...")
        shipping_agent_id = self.broker.get_agents_by_capability("create_shipment")[0].agent_id
        
        shipping_msg = Message(
            sender_id=self.agent_id,
            receiver_id=shipping_agent_id,
            message_type=MessageType.REQUEST,
            content={
                "action": "create_shipment",
                "order_id": order_id,
                "address": order_data.get("address")
            }
        )
        self.broker.send_message(shipping_msg)
        response = self._wait_response(shipping_agent_id, timeout=5)
        
        if response and response.content.get("status") == "success":
            shipment_id = response.content.get("shipment_id")
            result["steps"].append({
                "step": "create_shipment",
                "status": "success",
                "shipment_id": shipment_id
            })
            print(f"   ✓ Tạo đơn vận chuyển thành công (ID: {shipment_id})")
        else:
            result["steps"].append({
                "step": "create_shipment",
                "status": "failed"
            })
            print("   ✗ Tạo đơn vận chuyển thất bại")
            return result
        
        result["status"] = "completed"
        self.processed_orders[order_id] = result
        
        print(f"\n{'='*60}")
        print("✅ Xử lý đơn hàng hoàn tất thành công!")
        print(f"{'='*60}\n")
        
        return result
    
    def _wait_response(self, from_agent_id: str, timeout: int = 5) -> Optional[Message]:
        """
        Chờ phản hồi từ agent khác
        
        Args:
            from_agent_id: ID của agent gửi phản hồi
            timeout: Thời gian chờ (giây)
            
        Returns:
            Tin nhắn phản hồi hoặc None nếu timeout
        """
        import time
        start = time.time()
        
        while time.time() - start < timeout:
            try:
                message = self.message_queue.get(timeout=0.1)
                if message.sender_id == from_agent_id:
                    return message
                else:
                    self.message_queue.put(message)  # Đưa lại vào hàng đợi
            except:
                continue
        
        return None
    
    def process_message(self, message: Message) -> Optional[Message]:
        """Xử lý tin nhắn (không sử dụng trong orchestrator này)"""
        pass
    
    def get_capabilities(self) -> List[str]:
        return self.capabilities


# ============================================================================
# 5. UTILS - MONITORING (Theo dõi hệ thống)
# ============================================================================

class SystemMonitor:
    """Theo dõi trạng thái của hệ thống"""
    
    def __init__(self, broker: MessageBroker):
        self.broker = broker
    
    def print_system_status(self):
        """In trạng thái của toàn bộ hệ thống"""
        print("\n" + "="*60)
        print("📊 TRẠNG THÁI HỆ THỐNG")
        print("="*60)
        
        print(f"\n👥 Số lượng Agent: {len(self.broker.agents)}")
        for agent in self.broker.agents.values():
            print(f"  • {agent}: {agent.state.value}")
        
        print(f"\n📨 Tổng tin nhắn gửi: {len(self.broker.message_log)}")
        print("="*60 + "\n")
    
    def print_agent_capabilities(self):
        """In khả năng của mỗi agent"""
        print("\n" + "="*60)
        print("🔧 KHẢ NĂNG CỦA CÁC AGENT")
        print("="*60)
        
        for agent in self.broker.agents.values():
            caps = agent.get_capabilities()
            print(f"\n{agent.agent_name}:")
            for cap in caps:
                print(f"  ✓ {cap}")
        
        print("="*60 + "\n")


if __name__ == "__main__":
    pass
