"""
Quick Test - Verify Multi-Agent System
"""

from agent_system import (
    MessageBroker, InventoryAgent, PaymentAgent, ShippingAgent,
    OrderProcessingOrchestrator, SystemMonitor
)

def quick_test():
    """Chạy một test nhanh"""
    print("\n" + "="*70)
    print("🧪 QUICK TEST - Multi-Agent Architecture")
    print("="*70)
    
    # Tạo hệ thống
    broker = MessageBroker()
    
    # Tạo agents
    inventory = InventoryAgent()
    payment = PaymentAgent()
    shipping = ShippingAgent()
    orchestrator = OrderProcessingOrchestrator(broker)
    
    # Đăng ký
    print("\n✓ Đăng ký agents:")
    broker.register_agent(inventory)
    broker.register_agent(payment)
    broker.register_agent(shipping)
    broker.register_agent(orchestrator)
    
    # Hiển thị trạng thái
    monitor = SystemMonitor(broker)
    monitor.print_system_status()
    monitor.print_agent_capabilities()
    
    # Test 1: Đơn hàng thành công
    print("\n" + "="*70)
    print("TEST 1: Đơn hàng thành công")
    print("="*70)
    
    order1 = {
        "order_id": "TEST_001",
        "product_id": "product_001",
        "quantity": 1,
        "amount": 100.00,
        "address": "123 Main St"
    }
    
    result1 = orchestrator.process_order(order1)
    print(f"\n✓ Kết quả: {result1.get('status')}")
    
    # Test 2: Đơn hàng thất bại (sản phẩm hết)
    print("\n" + "="*70)
    print("TEST 2: Đơn hàng thất bại - Sản phẩm hết hàng")
    print("="*70)
    
    order2 = {
        "order_id": "TEST_002",
        "product_id": "product_003",  # Sản phẩm này hết hàng
        "quantity": 1,
        "amount": 50.00,
        "address": "456 Oak Ave"
    }
    
    result2 = orchestrator.process_order(order2)
    print(f"\n✓ Kết quả: {result2.get('status', 'unknown')}")
    
    # Thống kê tin nhắn
    print("\n" + "="*70)
    print("THỐNG KÊ TIN NHẮN")
    print("="*70)
    print(f"Tổng tin nhắn: {len(broker.message_log)}")
    print(f"Đơn hàng xử lý: {len(orchestrator.processed_orders)}")
    
    print("\n✅ TEST HOÀN THÀNH!\n")

if __name__ == "__main__":
    quick_test()
