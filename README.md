# Multi-Agent Architecture Implementation (Python)

Một hệ thống đầy đủ để xây dựng các ứng dụng dựa trên multi-agent architecture bằng Python, áp dụng OOP và Software Architecture Principles.

## 📋 Tổng quan dự án

```
multi-agent-architecture/
├── agent_system.py          # Core system - Base classes và abstractions
├── demo.py                  # Basic demos và use cases
├── advanced_demo.py         # Advanced features demos
└── README.md               # Documentation
```

## 🏗️ Kiến trúc hệ thống

### Các lớp cơ bản

1. **Message** - Đơn vị giao tiếp giữa agent
   - Chứa sender, receiver, type, content
   - Có priority và timestamp

2. **BaseAgent** - Abstract class cho tất cả agents
   - Định nghĩa giao diện chung
   - Quản lý trạng thái, message queue
   - Abstract methods: `process_message()`, `get_capabilities()`

3. **MessageBroker** - Trung tâm giao tiếp
   - Quản lý danh sách agents
   - Định tuyến tin nhắn
   - Hỗ trợ broadcast messaging

4. **SystemMonitor** - Theo dõi hệ thống
   - Hiển thị trạng thái agents
   - Liệt kê khả năng

### Concrete Agents

- **InventoryAgent** - Quản lý kho hàng
  - Kiểm tra tồn kho
  - Dự trữ sản phẩm
  
- **PaymentAgent** - Xử lý thanh toán
  - Xử lý giao dịch thanh toán
  - Theo dõi trạng thái thanh toán

- **ShippingAgent** - Quản lý vận chuyển
  - Tạo đơn vận chuyển
  - Theo dõi giao hàng

- **OrderProcessingOrchestrator** - Bộ phối hợp
  - Điều phối luồng xử lý đơn hàng
  - Quản lý dependencies giữa các agent

### Advanced Agents (trong advanced_demo.py)

- **WorkerAgent** - Workers xử lý công việc
- **LoadBalancerAgent** - Cân bằng tải
- **StateMachineAgent** - Quản lý trạng thái
- **TransactionManager** - Quản lý giao dịch ACID
- **EventBusAgent** - Event-driven architecture

## 🚀 Cách sử dụng

### 1. Chạy Basic Demo

```bash
cd Downloads\Multi-agent
python demo.py
```

Các demo bao gồm:
- Demo 1: Giao tiếp cơ bản giữa agents
- Demo 2: Xử lý đơn hàng hoàn chỉnh
- Demo 3: Xử lý lỗi và phục hồi
- Demo 4: Xử lý song parallel nhiều đơn hàng
- Demo 5: Kiến trúc hệ thống
- Demo 6: Design Patterns
- Demo 7: Ưu điểm và nhược điểm

### 2. Chạy Advanced Demo

```bash
cd Downloads\Multi-agent
python advanced_demo.py
```

Các advanced features:
- Load Balancing với Worker Pools
- State Machine Agent
- Transaction Management (ACID)
- Event-Driven Architecture

### 3. Sử dụng trong code của bạn

```python
from agent_system import MessageBroker, InventoryAgent, PaymentAgent
from agent_system import OrderProcessingOrchestrator

# Tạo hệ thống
broker = MessageBroker()

# Tạo agents
inventory = InventoryAgent()
payment = PaymentAgent()
shipping = ShippingAgent()

# Đăng ký
broker.register_agent(inventory)
broker.register_agent(payment)
broker.register_agent(shipping)

# Tạo orchestrator
orchestrator = OrderProcessingOrchestrator(broker)
broker.register_agent(orchestrator)

# Xử lý đơn hàng
order = {
    "order_id": "ORD_001",
    "product_id": "product_001",
    "quantity": 2,
    "amount": 500.00,
    "address": "123 Main Street"
}

result = orchestrator.process_order(order)
print(result)
```

## 📚 Các Design Patterns được áp dụng

1. **Abstract Factory Pattern**
   - `BaseAgent` là factory
   - Concrete agents là products

2. **Observer Pattern**
   - `MessageBroker` quan sát các agents
   - Gửi notification khi có events

3. **Mediator Pattern**
   - `MessageBroker` là mediator chính
   - Agents giao tiếp qua mediator

4. **Chain of Responsibility**
   - `OrderProcessingOrchestrator` xử lý qua nhiều bước
   - Mỗi bước là một responsibility

5. **Strategy Pattern**
   - Mỗi agent có strategy xử lý riêng
   - `process_message()` là strategy implementation

6. **Facade Pattern**
   - `OrderProcessingOrchestrator` ẩn độ phức tạp
   - Cung cấp giao diện đơn giản

## 🎯 SOLID Principles

### Single Responsibility
```python
# ✓ Mỗi agent có một trách nhiệm duy nhất
class InventoryAgent(BaseAgent):
    # Chỉ quản lý kho hàng
    pass

class PaymentAgent(BaseAgent):
    # Chỉ xử lý thanh toán
    pass
```

### Open/Closed Principle
```python
# ✓ Mở rộng bằng cách thêm agent mới, không sửa đổi cũ
class NewCustomAgent(BaseAgent):
    def process_message(self, message):
        # Custom logic
        pass
```

### Liskov Substitution
```python
# ✓ Bất kỳ agent nào có thể thay thế BaseAgent
def use_agent(agent: BaseAgent):
    agent.process_message(message)

use_agent(inventory)  # OK
use_agent(payment)    # OK
use_agent(new_agent)  # OK
```

### Interface Segregation
```python
# ✓ BaseAgent định nghĩa interface rõ ràng
class BaseAgent(ABC):
    @abstractmethod
    def process_message(self, message: Message):
        pass
    
    @abstractmethod
    def get_capabilities(self):
        pass
```

### Dependency Inversion
```python
# ✓ Phụ thuộc vào abstractions, không phụ thuộc vào concretions
class OrderProcessingOrchestrator(BaseAgent):
    def __init__(self, broker: MessageBroker):
        self.broker = broker  # Dependency injection
```

## 📊 Luồng xử lý đơn hàng

```
User Request
    │
    ▼
┌─────────────────────────────────────────┐
│ OrderProcessingOrchestrator             │
│ (Bộ phối hợp)                          │
└──────────────┬──────────────────────────┘
               │
    ┌──────────┼──────────┐
    │          │          │
    ▼          ▼          ▼
┌────────┐ ┌────────┐ ┌─────────┐
│Inventory│ │Payment │ │Shipping │
│Agent    │ │Agent   │ │Agent    │
└────────┘ └────────┘ └─────────┘
    │          │          │
    └──────────┼──────────┘
               │
               ▼
        ┌─────────────┐
        │MessageBroker│
        └─────────────┘
               │
               ▼
          Result ✅
```

## 🔄 Message Flow

```python
# 1. Tạo tin nhắn
message = Message(
    sender_id="orchestrator",
    receiver_id="inventory_agent",
    message_type=MessageType.REQUEST,
    content={"action": "check_stock", "product_id": "prod_001"}
)

# 2. Gửi qua broker
broker.send_message(message)

# 3. Agent nhận
inventory.receive_message(message)

# 4. Xử lý
response = inventory.process_message(message)

# 5. Trả về kết quả
broker.send_message(response)
```

## 🛡️ Error Handling

Hệ thống có built-in error handling:

```python
# 1. Message Error Type
Message(
    message_type=MessageType.ERROR,
    content={"error": "Stock not available"}
)

# 2. AgentState.ERROR
agent.set_state(AgentState.ERROR)

# 3. Try-catch trong process_message
try:
    # Process logic
except Exception as e:
    return Message(
        message_type=MessageType.ERROR,
        content={"error": str(e)}
    )
```

## 📈 Scalability

Hệ thống được thiết kế để dễ mở rộng:

### Thêm Agent Mới

```python
class CustomAgent(BaseAgent):
    def __init__(self, agent_id: str = "custom"):
        super().__init__(agent_id, "Custom Agent")
        self.capabilities = ["custom_action"]
    
    def process_message(self, message: Message):
        # Custom implementation
        pass
    
    def get_capabilities(self):
        return self.capabilities

# Đăng ký
custom = CustomAgent()
broker.register_agent(custom)
```

### Sửa đổi Luồng Xử lý

```python
# Chỉ cần thay đổi orchestrator
class CustomOrchestrator(OrderProcessingOrchestrator):
    def process_order(self, order_data):
        # Custom workflow
        # 1. Custom step A
        # 2. Custom step B
        # 3. Custom step C
        pass
```

## 💡 Best Practices

### 1. Luôn sử dụng MessageBroker
```python
# ✓ ĐÚNG
broker.send_message(message)

# ✗ SAI - Direct communication
agent1.send_message_directly_to(agent2)
```

### 2. Định nghĩa rõ ràng Capabilities
```python
# ✓ ĐÚNG
self.capabilities = ["check_stock", "reserve_stock"]

# ✗ SAI - Mơ hồ
self.capabilities = ["do_things"]
```

### 3. Xử lý Timeouts
```python
# ✓ Luôn có timeout khi chờ response
response = self._wait_response(agent_id, timeout=5)
if not response:
    # Handle timeout
```

### 4. Log và Monitor
```python
# ✓ Theo dõi trạng thái
monitor = SystemMonitor(broker)
monitor.print_system_status()
monitor.print_agent_capabilities()
```

### 5. Prioritize Messages
```python
# ✓ Có thể đặt priority
message = Message(
    ...,
    priority=10  # High priority
)
```

## ⚠️ Gotchas và Lưu ý

1. **Thread Safety**
   - Sử dụng locks khi truy cập shared resources
   - MessageQueue là thread-safe

2. **Deadlocks**
   - Tránh circular dependencies
   - Luôn có timeout

3. **Message Ordering**
   - Queue không đảm bảo thứ tự
   - Sử dụng timestamps nếu cần

4. **Performance**
   - Message overhead có thể ảnh hưởng
   - Batch messages nếu cần tốc độ cao

## 📖 Tài liệu thêm

### OOP Concepts
- Encapsulation
- Inheritance
- Polymorphism
- Abstraction

### Software Architecture
- Loose Coupling
- High Cohesion
- Separation of Concerns
- Dependency Injection

### Design Patterns
- Creational Patterns (Factory, Singleton)
- Structural Patterns (Adapter, Facade)
- Behavioral Patterns (Observer, Mediator, Strategy)


## 📝 Ví dụ thực tế sử dụng

### E-commerce Order Processing
```python
# File: ecommerce_system.py
from agent_system import *

broker = MessageBroker()
inventory = InventoryAgent()
payment = PaymentAgent()
shipping = ShippingAgent()
orchestrator = OrderProcessingOrchestrator(broker)

# Register all agents
broker.register_agent(inventory)
broker.register_agent(payment)
broker.register_agent(shipping)
broker.register_agent(orchestrator)

# Process customer orders
orders = [
    {"order_id": "ORD_001", ...},
    {"order_id": "ORD_002", ...},
    {"order_id": "ORD_003", ...},
]

for order in orders:
    result = orchestrator.process_order(order)
    if result.get("status") == "completed":
        # Send confirmation email
        pass
```

### Microservices Communication
```python
# Each service is an agent
class UserServiceAgent(BaseAgent):
    pass

class OrderServiceAgent(BaseAgent):
    pass

class PaymentServiceAgent(BaseAgent):
    pass

# They communicate through MessageBroker
# instead of direct HTTP calls
```


