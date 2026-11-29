import anthropic

client = anthropic.Anthropic()  # reads your key from the environment variable

message = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=500,
    messages=[
        {"role": "user", "content": "Explain what an API is in two sentences."}
    ],
)

print(message.content[0].text)
