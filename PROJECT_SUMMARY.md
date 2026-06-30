# Multi-Agent Architecture - Tóm tắt dự án

## 📦 Cấu trúc file

```
project/
├── agent_system.py          (24 KB) - Hệ thống cơ bản
├── demo.py                  (15 KB) - Demos cơ bản
├── advanced_demo.py         (19 KB) - Demos nâng cao
├── test.py                  (2.2 KB) - Quick test
└── README.md                (12 KB) - Tài liệu
```


## 🔧 Các thành phần chính

### Core Classes (agent_system.py)

#### 1. Message (Đơn vị giao tiếp)
```python
@dataclass
class Message:
    id: str                          # Unique ID
    sender_id: str                   # Từ agent nào
    receiver_id: str                 # Đến agent nào
    message_type: MessageType        # REQUEST, RESPONSE, EVENT, ERROR
    content: Dict[str, Any]          # Dữ liệu
    timestamp: datetime              # Khi nào
    priority: int                    # 0-10 (0=low, 10=high)
```

#### 2. MessageType (Loại tin nhắn)
```python
class MessageType(Enum):
    REQUEST = "request"              # Yêu cầu
    RESPONSE = "response"             # Phản hồi
    EVENT = "event"                  # Sự kiện
    ERROR = "error"                  # Lỗi
    NOTIFICATION = "notification"    # Thông báo
```

#### 3. AgentState (Trạng thái agent)
```python
class AgentState(Enum):
    IDLE = "idle"                    # Đang chờ
    BUSY = "busy"                    # Đang xử lý
    WAITING = "waiting"              # Chờ kết quả
    ERROR = "error"                  # Lỗi
    STOPPED = "stopped"              # Đã dừng
```

#### 4. BaseAgent (Lớp cơ bản cho tất cả agents)
```python
class BaseAgent(ABC):
    agent_id: str                    # Unique identifier
    agent_name: str                  # Tên mô tả
    state: AgentState                # Trạng thái hiện tại
    message_queue: Queue             # Hàng đợi tin nhắn
    message_history: List[Message]   # Lịch sử
    capabilities: List[str]          # Khả năng của agent
    
    @abstractmethod
    def process_message(message) -> Message:
        """Xử lý tin nhắn"""
    
    @abstractmethod
    def get_capabilities() -> List[str]:
        """Trả về danh sách khả năng"""
```

#### 5. MessageBroker (Trung tâm giao tiếp)
```python
class MessageBroker:
    agents: Dict[str, BaseAgent]     # Danh sách agents
    message_log: List[Message]       # Lịch sử tin nhắn
    
    def register_agent(agent):       # Đăng ký agent
    def send_message(message):       # Gửi tin nhắn
    def broadcast_message(message):  # Gửi broadcast
    def get_agents_by_capability():  # Tìm agents có khả năng
```

---

## 🏗️ Concrete Agents (agent_system.py)

### InventoryAgent
**Trách nhiệm**: Quản lý kho hàng

```python
Khả năng:
  ✓ check_stock        - Kiểm tra tồn kho
  ✓ reserve_stock      - Dự trữ sản phẩm
  ✓ update_stock       - Cập nhật tồn kho

Dữ liệu:
  inventory: Dict[str, int]  # product_id -> quantity
```

### PaymentAgent
**Trách nhiệm**: Xử lý thanh toán

```python
Khả năng:
  ✓ process_payment        - Xử lý giao dịch
  ✓ refund                 - Hoàn tiền
  ✓ get_payment_status     - Kiểm tra trạng thái

Dữ liệu:
  processed_payments: Dict[str, Dict]  # payment_id -> details
```

### ShippingAgent
**Trách nhiệm**: Quản lý vận chuyển

```python
Khả năng:
  ✓ create_shipment    - Tạo đơn vận chuyển
  ✓ track_shipment     - Theo dõi giao hàng
  ✓ update_shipment    - Cập nhật trạng thái

Dữ liệu:
  shipments: Dict[str, Dict]  # shipment_id -> details
```

### OrderProcessingOrchestrator
**Trách nhiệm**: Điều phối quá trình xử lý đơn hàng

```python
Khả năng:
  ✓ process_order      - Xử lý đơn hàng từ đầu đến cuối

Luồng xử lý (4 bước):
  1. Kiểm tra kho (InventoryAgent)
  2. Dự trữ sản phẩm (InventoryAgent)
  3. Xử lý thanh toán (PaymentAgent)
  4. Tạo đơn vận chuyển (ShippingAgent)
```

---

## 🚀 Advanced Agents (advanced_demo.py)

### WorkerAgent
```python
Mục đích: Xử lý công việc (tasks)
Dùng với: LoadBalancerAgent
Chỉ số: tasks_completed
```

### LoadBalancerAgent
```python
Mục đích: Phân phối công việc cho workers
Thuật toán: Round-Robin
Lợi ích:
  ✓ Cân bằng tải
  ✓ Tăng throughput
  ✓ Tránh quá tải một agent
```

### StateMachineAgent
```python
Mục đích: Quản lý trạng thái của một process
Ví dụ:
  new → validating → validated → processing → completed
  
Lợi ích:
  ✓ Đảm bảo transitions hợp lệ
  ✓ Rõ ràng về trạng thái
  ✓ Dễ debug
```

### TransactionManager
```python
Mục đích: Quản lý giao dịch ACID
Thao tác:
  ✓ begin_transaction()      - Bắt đầu
  ✓ add_operation()          - Thêm thao tác
  ✓ commit_transaction()     - Commit
  ✓ rollback_transaction()   - Rollback
```

### EventBusAgent
```python
Mục đích: Hệ thống sự kiện (Event-driven)
Thao tác:
  ✓ subscribe(agent, event)      - Đăng ký
  ✓ publish(event, data)         - Công bố
  
Ví dụ:
  order_placed → Notify inventory & shipping agents
  payment_completed → Notify shipping & notification agents
```

---

## 🔄 Luồng xử lý đơn hàng

```
START: User tạo đơn hàng
  │
  ├─→ [1] InventoryAgent.check_stock()
  │   └─→ Kiểm tra: Có hàng không?
  │       ├─→ YES → continue
  │       └─→ NO → FAIL
  │
  ├─→ [2] InventoryAgent.reserve_stock()
  │   └─→ Giữ chỗ hàng
  │       ├─→ Success → continue
  │       └─→ Fail → FAIL
  │
  ├─→ [3] PaymentAgent.process_payment()
  │   └─→ Xử lý thanh toán
  │       ├─→ Success → continue
  │       └─→ Fail → FAIL
  │
  ├─→ [4] ShippingAgent.create_shipment()
  │   └─→ Tạo đơn vận chuyển
  │       ├─→ Success → continue
  │       └─→ Fail → FAIL
  │
  └─→ END: Đơn hàng hoàn tất ✓
```

---

## 💬 Giao tiếp giữa Agents

### Cách 1: Point-to-Point (1-to-1)
```
Agent A → MessageBroker → Agent B
```

### Cách 2: Broadcast (1-to-many)
```
Agent A → MessageBroker → [Agent B, Agent C, Agent D]
```

### Cách 3: Event-Driven (publish-subscribe)
```
Agent A publishes event_type
↓
EventBus
↓
[All subscribers of event_type]
```

---

## ✅ Design Principles Áp dụng

### SOLID
- **S**ingle Responsibility: Mỗi agent có một trách nhiệm
- **O**pen/Closed: Mở rộng bằng thêm agent, không sửa cũ
- **L**iskov Substitution: Agents thay thế lẫn nhau
- **I**nterface Segregation: Interfaces rõ ràng
- **D**ependency Inversion: Phụ thuộc abstractions

### Loose Coupling
- Agents không biết về nhau
- Giao tiếp qua MessageBroker
- Dễ thay đổi implementation

### High Cohesion
- Mỗi agent tập trung công việc riêng
- Không trộn lẫn trách nhiệm
- Dễ hiểu, dễ bảo trì

---

## 🎮 Cách chạy

### 1. Quick Test (2 phút)
```bash
python test.py
```
Hiển thị: Đăng ký agents, trạng thái, khả năng

### 2. Basic Demos (10 phút)
```bash
python demo.py
```
Bao gồm:
- Demo 1-4: Các use case cơ bản
- Demo 5-7: Architecture & Design Patterns

### 3. Advanced Demos (5 phút)
```bash
python advanced_demo.py
```
Bao gồm:
- Load Balancing
- State Machine
- Transaction Management
- Event Bus

---

## 📚 Tài liệu bên trong code

Mỗi class/method có docstring chi tiết:

```python
def process_order(self, order_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Xử lý đơn hàng theo từng bước
    
    Args:
        order_data: Thông tin đơn hàng
        
    Returns:
        Kết quả xử lý
        
    Raises:
        Không raise, trả về error status
    """
```

---

## 🔍 Debugging Tips

### 1. Theo dõi trạng thái
```python
monitor = SystemMonitor(broker)
monitor.print_system_status()
```

### 2. Kiểm tra capabilities
```python
monitor.print_agent_capabilities()
```

### 3. Xem message history
```python
print(agent.message_history)
print(broker.message_log)
```

### 4. In state của agent
```python
print(agent.get_state())  # IDLE, BUSY, ERROR, etc.
```

---

## 🎯 Tiếp theo - Bạn có thể

1. **Thêm agent mới**
   - Inherit từ BaseAgent
   - Implement process_message()
   - Đăng ký với broker

2. **Tạo orchestrator custom**
   - Định nghĩa workflow riêng
   - Kết hợp agents khác nhau
   - Xử lý errors riêng

3. **Tích hợp database**
   - Thay thế in-memory storage
   - Thêm persistence
   - Quản lý transactions

4. **Thêm REST API**
   - API gateway agent
   - HTTP → Message conversion
   - Async processing

5. **Deployed phân tán**
   - Network communication
   - Service discovery
   - Load balancing thực tế

---

## 📖 Tham khảo

- **Python ABC**: https://docs.python.org/3/library/abc.html
- **Design Patterns**: Refactoring Guru, Gang of Four
- **SOLID Principles**: Uncle Bob's articles
- **Software Architecture**: Clean Architecture book

---

**Chúc bạn học tập hiệu quả!** 🚀

Nếu có câu hỏi, hãy nghiên cứu code trong các files:
- agent_system.py: Core implementation
- demo.py: Usage examples
- advanced_demo.py: Advanced patterns
