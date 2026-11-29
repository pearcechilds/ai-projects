import anthropic

client = anthropic.Anthropic()

conversation = []  # this list is the chatbot's memory

print("Chatbot ready. Type 'quit' to exit.\n")

while True:
    user_input = input("You: ")
    if user_input.lower() == "quit":
        break

    conversation.append({"role": "user", "content": user_input})

    response = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=1500,
        system="You are a friendly, concise assistant.",
        messages=conversation,
    )

    reply = response.content[0].text
    print(f"\nClaude: {reply}\n")

    conversation.append({"role": "assistant", "content": reply})
