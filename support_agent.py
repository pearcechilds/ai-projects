import json
import anthropic

client = anthropic.Anthropic()

# A fake "database" of orders. In a real product this would be a live system.
ORDERS = {
    "1001": {"status": "Shipped", "item": "Standard desk lamp x40", "eta": "12 December"},
    "1002": {"status": "Processing", "item": "Premium desk lamp x15", "eta": "16 December"},
    "1003": {"status": "Delivered", "item": "Desk lamp bulbs x100", "eta": "Delivered 2 December"},
}


def get_order_status(order_id):
    order = ORDERS.get(order_id)
    if order is None:
        return {"error": f"No order found with ID {order_id}"}
    return order


def cancel_order(order_id):
    order = ORDERS.get(order_id)
    if order is None:
        return {"error": f"No order found with ID {order_id}"}
    if order["status"] == "Delivered":
        return {"error": "This order has already been delivered and cannot be cancelled."}
    order["status"] = "Cancelled"
    return {"success": f"Order {order_id} has been cancelled."}


# This tells Claude which tools exist and how to use them.
tools = [
    {
        "name": "get_order_status",
        "description": "Look up the status of a customer order by its order ID. "
                       "Use this whenever the customer asks about an order.",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "The order ID, e.g. 1001"}
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "cancel_order",
        "description": "Cancel a customer order by its order ID. "
                       "Only use this when the customer clearly asks to cancel an order.",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "The order ID to cancel, e.g. 1001"}
            },
            "required": ["order_id"],
        },
    },
]

system_prompt = (
    "You are a friendly customer support assistant for a lighting company. "
    "Use the tools to look up and cancel orders. Never guess order details. "
    "Reply in plain text with no Markdown formatting."
)

messages = []
print("Support assistant ready. Type 'quit' to exit.\n")

while True:
    user_input = input("You: ")
    if user_input.lower() == "quit":
        break
    messages.append({"role": "user", "content": user_input})

    while True:
        response = client.messages.create(
            model="claude-sonnet-5-5",
            max_tokens=1500,
            system=system_prompt,
            tools=tools,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            break  # Claude has a final answer

        # Claude asked for one or more tools: run them and send the results back
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"  [tool call: {block.name}({block.input})]")
                if block.name == "get_order_status":
                    result = get_order_status(**block.input)
                elif block.name == "cancel_order":
                    result = cancel_order(**block.input)
                else:
                    result = {"error": f"Unknown tool: {block.name}"}
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })
        messages.append({"role": "user", "content": tool_results})

    reply = "".join(b.text for b in response.content if b.type == "text")
    print(f"\nClaude: {reply}\n")
