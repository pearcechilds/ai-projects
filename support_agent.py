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


# This tells Claude the tool exists and how to use it.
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
    }
]

system_prompt = (
    "You are a friendly customer support assistant for a lighting company. "
    "Use the tools to look up orders. Never guess order details."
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

        # Claude asked for a tool: run it and send the result back
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"  [tool call: {block.name}({block.input})]")
                result = get_order_status(**block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })
        messages.append({"role": "user", "content": tool_results})

    reply = "".join(b.text for b in response.content if b.type == "text")
    print(f"\nClaude: {reply}\n")
