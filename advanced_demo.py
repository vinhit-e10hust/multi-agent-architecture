"""
Advanced Multi-Agent Architecture Examples
Các tính năng nâng cao và mở rộng
"""

from agent_system import (
    BaseAgent, MessageBroker, Message, MessageType,
    AgentState, PaymentAgent, OrderProcessingOrchestrator
)
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import threading
import time


# ============================================================================
# 1. ADVANCED: AGENT POOL / LOAD BALANCING
# ============================================================================

class WorkerAgent(BaseAgent):
    """Agent worker xử lý công việc"""
    
    def __init__(self, agent_id: str, worker_id: int):
        super().__init__(agent_id, f"Worker {worker_id}")
        self.worker_id = worker_id
        self.tasks_completed = 0
        self.capabilities = ["process_task"]
    
    def process_message(self, message: Message) -> Optional[Message]:
        """Xử lý công việc"""
        self.set_state(AgentState.BUSY)
        
        try:
            task_id = message.content.get("task_id")
            task_data = message.content.get("data")
            
            # Mô phỏng xử lý
            time.sleep(0.5)
            
            self.tasks_completed += 1
            
            return Message(
                sender_id=self.agent_id,
                receiver_id=message.sender_id,
                message_type=MessageType.RESPONSE,
                content={
                    "status": "success",
                    "task_id": task_id,
                    "result": f"Processed by {self.agent_name}: {task_data}",
                    "worker_id": self.worker_id
                }
            )
        finally:
            self.set_state(AgentState.IDLE)
    
    def get_capabilities(self) -> List[str]:
        return self.capabilities


class LoadBalancerAgent(BaseAgent):
    """Agent cân bằng tải - phân phối công việc"""
    
    def __init__(self, broker: MessageBroker):
        super().__init__("load_balancer", "Load Balancer")
        self.broker = broker
        self.worker_agents: List[BaseAgent] = []
        self.current_worker_index = 0
        self.capabilities = ["distribute_task"]
    
    def register_workers(self, workers: List[BaseAgent]):
        """Đăng ký danh sách workers"""
        self.worker_agents = workers
        print(f"✓ Load Balancer đã đăng ký {len(workers)} workers")
    
    def distribute_task(self, task_id: str, task_data: Any) -> Optional[Message]:
        """
        Phân phối công việc cho workers (Round-Robin)
        
        Args:
            task_id: ID của công việc
            task_data: Dữ liệu công việc
            
        Returns:
            Kết quả xử lý
        """
        if not self.worker_agents:
            return None
        
        # Round-Robin: chọn worker tiếp theo
        worker = self.worker_agents[self.current_worker_index]
        self.current_worker_index = (self.current_worker_index + 1) % len(self.worker_agents)
        
        print(f"  → Phân phối task {task_id} cho {worker.agent_name}")
        
        msg = Message(
            sender_id=self.agent_id,
            receiver_id=worker.agent_id,
            message_type=MessageType.REQUEST,
            content={
                "task_id": task_id,
                "data": task_data
            }
        )
        self.broker.send_message(msg)
        
        # Chờ kết quả
        return self._wait_response(worker.agent_id, timeout=5)
    
    def _wait_response(self, from_agent_id: str, timeout: int = 5) -> Optional[Message]:
        """Chờ phản hồi"""
        import time
        start = time.time()
        
        while time.time() - start < timeout:
            try:
                message = self.message_queue.get(timeout=0.1)
                if message.sender_id == from_agent_id:
                    return message
                else:
                    self.message_queue.put(message)
            except:
                continue
        
        return None
    
    def process_message(self, message: Message) -> Optional[Message]:
        pass
    
    def get_capabilities(self) -> List[str]:
        return self.capabilities


# ============================================================================
# 2. ADVANCED: STATE MACHINE AGENT
# ============================================================================

class StateMachineAgent(BaseAgent):
    """Agent sử dụng State Machine"""
    
    @dataclass
    class State:
        name: str
        allowed_transitions: List[str]
    
    def __init__(self, agent_id: str):
        super().__init__(agent_id, "State Machine Agent")
        
        # Định nghĩa các trạng thái
        self.states = {
            "new": self.State("new", ["validating", "rejected"]),
            "validating": self.State("validating", ["validated", "invalid"]),
            "validated": self.State("validated", ["processing", "rejected"]),
            "processing": self.State("processing", ["completed", "error"]),
            "completed": self.State("completed", []),
            "rejected": self.State("rejected", []),
            "error": self.State("error", ["retry", "failed"]),
            "retry": self.State("retry", ["processing", "failed"]),
            "failed": self.State("failed", [])
        }
        
        self.current_state = "new"
        self.capabilities = ["transition"]
    
    def process_message(self, message: Message) -> Optional[Message]:
        """Xử lý chuyển trạng thái"""
        action = message.content.get("action")
        
        if action == "transition":
            next_state = message.content.get("next_state")
            return self.transition(next_state)
        
        return None
    
    def transition(self, next_state: str) -> Message:
        """
        Chuyển sang trạng thái mới
        
        Args:
            next_state: Trạng thái tiếp theo
            
        Returns:
            Kết quả chuyển trạng thái
        """
        current = self.states[self.current_state]
        
        if next_state in current.allowed_transitions:
            self.current_state = next_state
            return Message(
                sender_id=self.agent_id,
                message_type=MessageType.RESPONSE,
                content={
                    "status": "success",
                    "from_state": current.name,
                    "to_state": next_state,
                    "message": f"Chuyển từ {current.name} → {next_state}"
                }
            )
        else:
            return Message(
                sender_id=self.agent_id,
                message_type=MessageType.RESPONSE,
                content={
                    "status": "failed",
                    "current_state": self.current_state,
                    "attempted_state": next_state,
                    "message": f"Không thể chuyển từ {self.current_state} → {next_state}"
                }
            )
    
    def get_capabilities(self) -> List[str]:
        return self.capabilities
    
    def print_state_diagram(self):
        """In diagram trạng thái"""
        print("\n📊 STATE MACHINE DIAGRAM:")
        print("\n  new")
        print("   ├─→ validating ─→ validated ─→ processing ─→ completed ✓")
        print("   └─→ rejected ✗")
        print("\n  error")
        print("   ├─→ retry ─→ processing")
        print("   └─→ failed ✗\n")


# ============================================================================
# 3. ADVANCED: CONTEXT MANAGER FOR TRANSACTIONS
# ============================================================================

class TransactionManager(BaseAgent):
    """Agent quản lý giao dịch với ACID properties"""
    
    def __init__(self, agent_id: str = "transaction_manager"):
        super().__init__(agent_id, "Transaction Manager")
        self.transactions: Dict[str, Dict] = {}
        self.capabilities = ["begin", "commit", "rollback"]
    
    def begin_transaction(self, transaction_id: str) -> Message:
        """Bắt đầu giao dịch"""
        self.transactions[transaction_id] = {
            "id": transaction_id,
            "status": "active",
            "operations": [],
            "created_at": time.time()
        }
        
        return Message(
            sender_id=self.agent_id,
            message_type=MessageType.RESPONSE,
            content={
                "status": "success",
                "transaction_id": transaction_id,
                "message": "Giao dịch đã bắt đầu"
            }
        )
    
    def add_operation(self, transaction_id: str, operation: Dict):
        """Thêm thao tác vào giao dịch"""
        if transaction_id in self.transactions:
            self.transactions[transaction_id]["operations"].append(operation)
    
    def commit_transaction(self, transaction_id: str) -> Message:
        """Commit giao dịch"""
        if transaction_id not in self.transactions:
            return Message(
                sender_id=self.agent_id,
                message_type=MessageType.RESPONSE,
                content={
                    "status": "failed",
                    "message": "Giao dịch không tồn tại"
                }
            )
        
        txn = self.transactions[transaction_id]
        txn["status"] = "committed"
        
        return Message(
            sender_id=self.agent_id,
            message_type=MessageType.RESPONSE,
            content={
                "status": "success",
                "transaction_id": transaction_id,
                "operations_count": len(txn["operations"]),
                "message": "Giao dịch đã được commit"
            }
        )
    
    def rollback_transaction(self, transaction_id: str) -> Message:
        """Rollback giao dịch"""
        if transaction_id not in self.transactions:
            return Message(
                sender_id=self.agent_id,
                message_type=MessageType.RESPONSE,
                content={
                    "status": "failed",
                    "message": "Giao dịch không tồn tại"
                }
            )
        
        txn = self.transactions[transaction_id]
        operations_count = len(txn["operations"])
        txn["status"] = "rolled_back"
        txn["operations"] = []
        
        return Message(
            sender_id=self.agent_id,
            message_type=MessageType.RESPONSE,
            content={
                "status": "success",
                "transaction_id": transaction_id,
                "rolled_back_operations": operations_count,
                "message": "Giao dịch đã được rollback"
            }
        )
    
    def process_message(self, message: Message) -> Optional[Message]:
        action = message.content.get("action")
        
        if action == "begin":
            return self.begin_transaction(message.content.get("transaction_id"))
        elif action == "commit":
            return self.commit_transaction(message.content.get("transaction_id"))
        elif action == "rollback":
            return self.rollback_transaction(message.content.get("transaction_id"))
        
        return None
    
    def get_capabilities(self) -> List[str]:
        return self.capabilities


# ============================================================================
# 4. ADVANCED: EVENT-DRIVEN AGENT
# ============================================================================

class EventBusAgent(BaseAgent):
    """Agent quản lý sự kiện (Event Bus)"""
    
    def __init__(self):
        super().__init__("event_bus", "Event Bus")
        self.subscribers: Dict[str, List[str]] = {}  # event_type -> [agent_ids]
        self.event_history: List[Message] = []
        self.capabilities = ["subscribe", "publish"]
    
    def subscribe(self, agent_id: str, event_type: str) -> None:
        """Đăng ký nhận sự kiện"""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        
        if agent_id not in self.subscribers[event_type]:
            self.subscribers[event_type].append(agent_id)
            print(f"  ✓ {agent_id} đã đăng ký sự kiện: {event_type}")
    
    def unsubscribe(self, agent_id: str, event_type: str) -> None:
        """Hủy đăng ký sự kiện"""
        if event_type in self.subscribers:
            self.subscribers[event_type].remove(agent_id)
    
    def publish(self, event_type: str, event_data: Dict) -> None:
        """Công bố sự kiện cho tất cả subscribers"""
        if event_type in self.subscribers:
            print(f"\n📢 Sự kiện '{event_type}' được công bố:")
            for agent_id in self.subscribers[event_type]:
                print(f"   → Gửi đến {agent_id}")
                # Trong thực tế sẽ gửi thông qua message broker
    
    def process_message(self, message: Message) -> Optional[Message]:
        action = message.content.get("action")
        
        if action == "subscribe":
            event_type = message.content.get("event_type")
            self.subscribe(message.sender_id, event_type)
        elif action == "publish":
            event_type = message.content.get("event_type")
            event_data = message.content.get("data")
            self.publish(event_type, event_data)
        
        return None
    
    def get_capabilities(self) -> List[str]:
        return self.capabilities


# ============================================================================
# DEMO ADVANCED FEATURES
# ============================================================================

def demo_load_balancing():
    """Demo: Load Balancing với Worker Pools"""
    print("\n" + "="*70)
    print("ADVANCED DEMO 1: LOAD BALANCING VỚI WORKER POOLS")
    print("="*70)
    
    broker = MessageBroker()
    
    # Tạo workers
    workers = [
        WorkerAgent("worker_1", 1),
        WorkerAgent("worker_2", 2),
        WorkerAgent("worker_3", 3),
    ]
    
    # Đăng ký workers
    for worker in workers:
        broker.register_agent(worker)
    
    # Tạo load balancer
    load_balancer = LoadBalancerAgent(broker)
    broker.register_agent(load_balancer)
    
    print("\n🚀 Phân phối 9 công việc cho 3 workers:\n")
    
    for i in range(9):
        task_id = f"TASK_{i+1:03d}"
        task_data = f"Data_{i+1}"
        
        print(f"Task {i+1}/9:")
        result = load_balancer.distribute_task(task_id, task_data)
        
        if result:
            print(f"  ✓ Kết quả: {result.content.get('result')}\n")
    
    # Thống kê
    print("📊 THỐNG KÊ WORKERS:")
    for worker in workers:
        print(f"  • {worker.agent_name}: {worker.tasks_completed} tasks")


def demo_state_machine():
    """Demo: State Machine Agent"""
    print("\n" + "="*70)
    print("ADVANCED DEMO 2: STATE MACHINE AGENT")
    print("="*70)
    
    agent = StateMachineAgent("sm_agent")
    agent.print_state_diagram()
    
    print("📋 Luồng chuyển trạng thái:\n")
    
    transitions = [
        ("validating", "Bắt đầu xác thực"),
        ("validated", "Xác thực thành công"),
        ("processing", "Bắt đầu xử lý"),
        ("completed", "Xử lý hoàn tất"),
    ]
    
    for next_state, description in transitions:
        print(f"  {description}")
        result = agent.transition(next_state)
        
        if result.content.get("status") == "success":
            print(f"    ✓ {result.content.get('message')}\n")
        else:
            print(f"    ✗ {result.content.get('message')}\n")
    
    print(f"✅ Trạng thái cuối: {agent.current_state}")


def demo_transaction_management():
    """Demo: Transaction Management"""
    print("\n" + "="*70)
    print("ADVANCED DEMO 3: TRANSACTION MANAGEMENT")
    print("="*70)
    
    txn_manager = TransactionManager()
    
    print("\n💳 Quản lý giao dịch ACID:\n")
    
    # Scenario 1: Commit thành công
    print("📌 Scenario 1: Commit thành công")
    result = txn_manager.begin_transaction("TXN_001")
    print(f"  1. Bắt đầu: {result.content.get('message')}")
    
    txn_manager.add_operation("TXN_001", {"type": "debit", "amount": 100})
    txn_manager.add_operation("TXN_001", {"type": "credit", "amount": 100})
    print(f"  2. Thêm 2 thao tác")
    
    result = txn_manager.commit_transaction("TXN_001")
    print(f"  3. Commit: {result.content.get('message')}")
    
    # Scenario 2: Rollback
    print("\n📌 Scenario 2: Rollback")
    result = txn_manager.begin_transaction("TXN_002")
    print(f"  1. Bắt đầu: {result.content.get('message')}")
    
    txn_manager.add_operation("TXN_002", {"type": "transfer", "amount": 500})
    print(f"  2. Thêm 1 thao tác")
    
    result = txn_manager.rollback_transaction("TXN_002")
    print(f"  3. Rollback: {result.content.get('message')}")


def demo_event_bus():
    """Demo: Event Bus"""
    print("\n" + "="*70)
    print("ADVANCED DEMO 4: EVENT-DRIVEN ARCHITECTURE")
    print("="*70)
    
    event_bus = EventBusAgent()
    
    print("\n📡 Hệ thống Event Bus:\n")
    
    # Subscribers đăng ký
    print("Đăng ký Events:")
    event_bus.subscribe("agent_1", "order_placed")
    event_bus.subscribe("agent_2", "order_placed")
    event_bus.subscribe("agent_3", "payment_completed")
    event_bus.subscribe("agent_1", "payment_completed")
    
    # Publish events
    print("\nCông bố Events:")
    event_bus.publish("order_placed", {"order_id": "ORD_001"})
    event_bus.publish("payment_completed", {"payment_id": "PAY_001"})
    
    # Hiển thị subscribers
    print("\n📊 Danh sách Subscribers:")
    for event_type, subscribers in event_bus.subscribers.items():
        print(f"  • {event_type}: {', '.join(subscribers)}")


def main():
    """Chạy tất cả advanced demos"""
    
    print("\n" + "="*70)
    print("MULTI-AGENT ARCHITECTURE - ADVANCED FEATURES")
    print("="*70)
    
    # Demo 1: Load Balancing
    demo_load_balancing()
    input("\n⏸️  Bấm Enter để tiếp tục...\n")
    
    # Demo 2: State Machine
    demo_state_machine()
    input("\n⏸️  Bấm Enter để tiếp tục...\n")
    
    # Demo 3: Transaction Management
    demo_transaction_management()
    input("\n⏸️  Bấm Enter để tiếp tục...\n")
    
    # Demo 4: Event Bus
    demo_event_bus()
    
    print("\n" + "="*70)
    print("✅ ĐÃ HOÀN THÀNH TẤT CẢ ADVANCED DEMOS!")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
