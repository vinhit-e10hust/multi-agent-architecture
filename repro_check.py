from agent_system import MessageBroker, InventoryAgent, PaymentAgent, ShippingAgent, OrderProcessingOrchestrator

broker = MessageBroker()
inventory = InventoryAgent()
payment = PaymentAgent()
shipping = ShippingAgent()
orchestrator = OrderProcessingOrchestrator(broker)

broker.register_agent(inventory)
broker.register_agent(payment)
broker.register_agent(shipping)
broker.register_agent(orchestrator)

order = {
    'order_id': 'TEST_001',
    'product_id': 'product_001',
    'quantity': 1,
    'amount': 100.0,
    'address': '123 Main St'
}

result = orchestrator.process_order(order)
print(result)
