"""
Demo: Multi-Agent Architecture
Ví dụ thực tế: Hệ thống xử lý đơn hàng
"""

from agent_system import (
    MessageBroker,
    InventoryAgent,
    PaymentAgent,
    ShippingAgent,
    OrderProcessingOrchestrator,
    SystemMonitor
)


def demo_basic_agent_communication():
    """Demo 1: Giao tiếp cơ bản giữa các agent"""
    print("\n" + "="*70)
    print("DEMO 1: GIAO TIẾP CƠ BẢN GIỮA CÁC AGENT")
    print("="*70)
    
    # Tạo message broker
    broker = MessageBroker()
    
    # Tạo các agent
    inventory = InventoryAgent()
    payment = PaymentAgent()
    shipping = ShippingAgent()
    
    # Đăng ký các agent
    broker.register_agent(inventory)
    broker.register_agent(payment)
    broker.register_agent(shipping)
    
    # Hiển thị trạng thái
    monitor = SystemMonitor(broker)
    monitor.print_system_status()
    monitor.print_agent_capabilities()
    
    return broker


def demo_order_processing():
    """Demo 2: Xử lý đơn hàng hoàn chỉnh"""
    print("\n" + "="*70)
    print("DEMO 2: XỬ LÝ ĐƠN HÀNG HOÀN CHỈNH")
    print("="*70)
    
    # Thiết lập hệ thống
    broker = MessageBroker()
    
    inventory = InventoryAgent()
    payment = PaymentAgent()
    shipping = ShippingAgent()
    orchestrator = OrderProcessingOrchestrator(broker)
    
    broker.register_agent(inventory)
    broker.register_agent(payment)
    broker.register_agent(shipping)
    broker.register_agent(orchestrator)
    
    # Tạo đơn hàng 1
    order1 = {
        "order_id": "ORD_001",
        "product_id": "product_001",
        "quantity": 2,
        "amount": 500.00,
        "address": "123 Nguyễn Huệ, TP.HCM"
    }
    
    result1 = orchestrator.process_order(order1)
    print_order_result(result1)
    
    # Tạo đơn hàng 2 (sản phẩm có sẵn)
    order2 = {
        "order_id": "ORD_002",
        "product_id": "product_002",
        "quantity": 1,
        "amount": 300.00,
        "address": "456 Trần Hưng Đạo, Hà Nội"
    }
    
    result2 = orchestrator.process_order(order2)
    print_order_result(result2)
    
    # Tạo đơn hàng 3 (sản phẩm hết hàng)
    order3 = {
        "order_id": "ORD_003",
        "product_id": "product_003",
        "quantity": 5,
        "amount": 1000.00,
        "address": "789 Lê Lợi, Đà Nẵng"
    }
    
    result3 = orchestrator.process_order(order3)
    print_order_result(result3)
    
    # Hiển thị thống kê
    print("\n" + "="*70)
    print("THỐNG KÊ CUỐI CÙNG")
    print("="*70)
    monitor = SystemMonitor(broker)
    monitor.print_system_status()
    
    return broker


def demo_agent_failures_and_recovery():
    """Demo 3: Xử lý lỗi và phục hồi"""
    print("\n" + "="*70)
    print("DEMO 3: XỬ LÝ LỖI VÀ PHỤC HỒI")
    print("="*70)
    
    broker = MessageBroker()
    
    inventory = InventoryAgent()
    payment = PaymentAgent()
    shipping = ShippingAgent()
    orchestrator = OrderProcessingOrchestrator(broker)
    
    broker.register_agent(inventory)
    broker.register_agent(payment)
    broker.register_agent(shipping)
    broker.register_agent(orchestrator)
    
    # Thử xử lý đơn hàng với sản phẩm hết hàng
    order_fail = {
        "order_id": "ORD_FAIL_001",
        "product_id": "product_003",  # Sản phẩm này hết hàng
        "quantity": 1,
        "amount": 100.00,
        "address": "Invalid Address"
    }
    
    result = orchestrator.process_order(order_fail)
    
    print("\n📋 Chi tiết quá trình:")
    for step in result.get("steps", []):
        status_icon = "✓" if step.get("status") == "success" else "✗"
        print(f"  {status_icon} {step.get('step')}: {step.get('status')}")
    
    print(f"\n📊 Kết quả chung: {result.get('status', 'unknown')}")


def demo_parallel_processing():
    """Demo 4: Xử lý song song"""
    print("\n" + "="*70)
    print("DEMO 4: XỬ LÝ SONG SONG NHIỀU ĐƠN HÀNG")
    print("="*70)
    
    broker = MessageBroker()
    
    inventory = InventoryAgent()
    payment = PaymentAgent()
    shipping = ShippingAgent()
    orchestrator = OrderProcessingOrchestrator(broker)
    
    broker.register_agent(inventory)
    broker.register_agent(payment)
    broker.register_agent(shipping)
    broker.register_agent(orchestrator)
    
    # Danh sách đơn hàng
    orders = [
        {
            "order_id": "ORD_PARALLEL_001",
            "product_id": "product_001",
            "quantity": 1,
            "amount": 200.00,
            "address": "Địa chỉ 1"
        },
        {
            "order_id": "ORD_PARALLEL_002",
            "product_id": "product_002",
            "quantity": 2,
            "amount": 400.00,
            "address": "Địa chỉ 2"
        },
        {
            "order_id": "ORD_PARALLEL_003",
            "product_id": "product_001",
            "quantity": 1,
            "amount": 200.00,
            "address": "Địa chỉ 3"
        }
    ]
    
    print("\n🚀 Xử lý nhiều đơn hàng:\n")
    
    for order in orders:
        print(f"\n📦 Đơn hàng: {order['order_id']}")
        result = orchestrator.process_order(order)
        print(f"   → Trạng thái: {result.get('status', 'unknown')}")


def print_order_result(result):
    """In kết quả xử lý đơn hàng"""
    print("\n📋 KẾT QUẢ:")
    print(f"  Đơn hàng: {result.get('order_id')}")
    print(f"  Trạng thái: {result.get('status', 'unknown')}")
    
    print("\n  Chi tiết từng bước:")
    for step in result.get("steps", []):
        status_emoji = "✓" if step.get("status") == "success" else "✗"
        print(f"    {status_emoji} {step.get('step')}: {step.get('status')}")
        if step.get('message'):
            print(f"       └─ {step.get('message')}")


def demo_system_architecture():
    """Demo 5: Minh họa kiến trúc hệ thống"""
    print("\n" + "="*70)
    print("DEMO 5: KIẾN TRÚC HỆ THỐNG")
    print("="*70)
    
    architecture = """
    
    ┌─────────────────────────────────────────────────────────┐
    │         USER REQUEST (Đơn hàng mới)                     │
    └──────────────────────┬──────────────────────────────────┘
                           │
                           ▼
    ┌─────────────────────────────────────────────────────────┐
    │      ORDER PROCESSING ORCHESTRATOR (Bộ phối hợp)       │
    │  - Điều phối luồng xử lý                                │
    │  - Gửi yêu cầu đến các agent                            │
    │  - Theo dõi trạng thái                                  │
    └──────┬──────────────┬──────────────┬────────────────────┘
           │              │              │
           ▼              ▼              ▼
    ┌────────────┐  ┌──────────┐  ┌─────────────┐
    │ INVENTORY  │  │ PAYMENT  │  │  SHIPPING   │
    │  AGENT     │  │  AGENT   │  │   AGENT     │
    │            │  │          │  │             │
    │ Kiểm tra   │  │Xử lý     │  │Tạo đơn      │
    │ kho hàng   │  │thanh toán│  │vận chuyển   │
    └────────────┘  └──────────┘  └─────────────┘
           │              │              │
           └──────────────┴──────────────┘
                           │
                           ▼
           ┌─────────────────────────────────┐
           │   MESSAGE BROKER                │
           │  (Trung tâm giao tiếp)         │
           │  - Định tuyến tin nhắn         │
           │  - Log lịch sử                 │
           └─────────────────────────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   DATABASE  │
                    │   (Cache)   │
                    └─────────────┘
    
    LUỒNG XỬ LÝ:
    1️⃣  Kiểm tra kho → Nếu OK → 2️⃣
    2️⃣  Dự trữ sản phẩm → Nếu OK → 3️⃣
    3️⃣  Xử lý thanh toán → Nếu OK → 4️⃣
    4️⃣  Tạo đơn vận chuyển → HOÀN THÀNH ✅
    
    Nếu bất kỳ bước nào THẤT BẠI ❌ → Dừng quy trình
    """
    
    print(architecture)


def demo_design_patterns():
    """Demo 6: Các Design Patterns được sử dụng"""
    print("\n" + "="*70)
    print("DEMO 6: DESIGN PATTERNS VÀ NGUYÊN LÝ")
    print("="*70)
    
    patterns = """
    
    📐 DESIGN PATTERNS ĐƯỢC ÁP DỤNG:
    
    1. ABSTRACT FACTORY PATTERN
       └─ BaseAgent: Định nghĩa giao diện chung
       └─ InventoryAgent, PaymentAgent, etc: Implementer cụ thể
    
    2. OBSERVER PATTERN
       └─ MessageBroker: Người quan sát chính
       └─ Agents: Các thành phần cần theo dõi
       └─ Gửi thông báo khi có sự kiện
    
    3. MEDIATOR PATTERN
       └─ MessageBroker: Trung gian giao tiếp
       └─ Agents không giao tiếp trực tiếp
       └─ Tất cả tin nhắn đi qua MessageBroker
    
    4. CHAIN OF RESPONSIBILITY
       └─ OrderProcessingOrchestrator
       └─ Xử lý đơn hàng qua nhiều bước
       └─ Mỗi bước là một trách nhiệm
    
    5. STRATEGY PATTERN
       └─ Mỗi agent có strategy xử lý riêng
       └─ process_message() là chiến lược cụ thể
    
    6. FACADE PATTERN
       └─ OrderProcessingOrchestrator
       └─ Ẩn độ phức tạp của hệ thống
       └─ Cung cấp giao diện đơn giản
    
    
    🏗️  NGUYÊN LÝ THIẾT KẾ:
    
    • SOLID Principles:
      - S (Single Responsibility): Mỗi agent có một nhiệm vụ
      - O (Open/Closed): Mở rộng (thêm agent mới), đóng sửa đổi
      - L (Liskov Substitution): Các agent thay thế lẫn nhau
      - I (Interface Segregation): BaseAgent định nghĩa rõ ràng
      - D (Dependency Inversion): Phụ thuộc vào abstractions
    
    • Loose Coupling:
      - Agents không biết về nhau
      - Giao tiếp qua MessageBroker
      - Dễ dàng thêm/xóa agent
    
    • High Cohesion:
      - Mỗi agent tập trung vào công việc riêng
      - Không trộn lẫn trách nhiệm
    
    • Scalability:
      - Dễ thêm agents mới
      - Hệ thống không bị phối hợp chặt chẽ
      - Có thể triển khai phân tán
    """
    
    print(patterns)


def demo_advantages_and_disadvantages():
    """Demo 7: Ưu điểm và nhược điểm"""
    print("\n" + "="*70)
    print("DEMO 7: ƯU ĐIỂM VÀ NHƯỢC ĐIỂM")
    print("="*70)
    
    info = """
    
    ✅ ƯU ĐIỂM:
    
    1. SCALABILITY (Khả năng mở rộng)
       └─ Dễ thêm agent mới mà không ảnh hưởng agent cũ
       └─ Hệ thống có thể phát triển mà không bị tắt
    
    2. MAINTAINABILITY (Dễ bảo trì)
       └─ Mỗi agent độc lập, dễ kiểm tra và sửa lỗi
       └─ Code rõ ràng, dễ hiểu
    
    3. REUSABILITY (Tái sử dụng)
       └─ Agents có thể tái sử dụng trong các hệ thống khác
       └─ Không phụ thuộc vào bối cảnh
    
    4. RESILIENCE (Khả năng phục hồi)
       └─ Nếu một agent lỗi, hệ thống vẫn hoạt động
       └─ Dễ triển khai error handling
    
    5. PARALLEL PROCESSING (Xử lý song song)
       └─ Các agent hoạt động độc lập
       └─ Tăng hiệu suất xử lý
    
    6. FLEXIBILITY (Linh hoạt)
       └─ Dễ thay đổi luồng xử lý
       └─ Dễ tích hợp với hệ thống khác
    
    
    ❌ NHƯỢC ĐIỂM:
    
    1. COMPLEXITY (Độ phức tạp)
       └─ Thiết kế khó hơn so với monolithic
       └─ Cần hiểu biết về messaging patterns
    
    2. DEBUGGING (Khó debug)
       └─ Khó theo dõi luồng thực thi
       └─ Race conditions có thể xảy ra
    
    3. CONSISTENCY (Độ nhất quán)
       └─ Khó đảm bảo dữ liệu nhất quán
       └─ Cần cơ chế đồng bộ hóa
    
    4. LATENCY (Độ trễ)
       └─ Giao tiếp qua message broker có overhead
       └─ Network delay nếu ở các máy khác
    
    5. LEARNING CURVE (Cong học tập)
       └─ Team cần thời gian học tập
       └─ Cần kinh nghiệm với distributed systems
    
    6. MONITORING (Theo dõi khó)
       └─ Cần tools để monitor toàn bộ hệ thống
       └─ Khó xác định bottleneck
    
    
    💡 KHI NÀO DÙNG MULTI-AGENT:
    
    ✓ Hệ thống phức tạp với nhiều tác vụ độc lập
    ✓ Cần khả năng mở rộng cao
    ✓ Các module cần tái sử dụng
    ✓ Hệ thống phân tán
    ✓ Cần xử lý đồng thời nhiều yêu cầu
    
    ✗ Hệ thống đơn giản, monolithic là đủ
    ✗ Performance là yêu cầu tuyệt đối
    ✗ Team nhỏ, ít kinh nghiệm
    """
    
    print(info)


def main():
    """Chạy tất cả demos"""
    
    # Demo 1: Giao tiếp cơ bản
    demo_basic_agent_communication()
    
    input("\n⏸️  Bấm Enter để tiếp tục Demo 2...\n")
    
    # Demo 2: Xử lý đơn hàng
    demo_order_processing()
    
    input("\n⏸️  Bấm Enter để tiếp tục Demo 3...\n")
    
    # Demo 3: Xử lý lỗi
    demo_agent_failures_and_recovery()
    
    input("\n⏸️  Bấm Enter để tiếp tục Demo 4...\n")
    
    # Demo 4: Xử lý song song
    demo_parallel_processing()
    
    input("\n⏸️  Bấm Enter để tiếp tục Demo 5...\n")
    
    # Demo 5: Kiến trúc
    demo_system_architecture()
    
    input("\n⏸️  Bấm Enter để tiếp tục Demo 6...\n")
    
    # Demo 6: Design Patterns
    demo_design_patterns()
    
    input("\n⏸️  Bấm Enter để tiếp tục Demo 7...\n")
    
    # Demo 7: Ưu/nhược điểm
    demo_advantages_and_disadvantages()
    
    print("\n" + "="*70)
    print("✅ ĐÃ HOÀN THÀNH TẤT CẢ DEMOS!")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
