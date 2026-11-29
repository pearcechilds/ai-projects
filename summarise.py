import anthropic

client = anthropic.Anthropic()

with open("notes.txt", "r", encoding="utf-8") as f:
    document = f.read()

prompt = f"""Summarise the document below for a busy reader.

Give me:
1. A two-sentence overview
2. The 3-5 key points as bullet points
3. Any action items or deadlines mentioned (say "None" if there are none)

Document:
{document}"""

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1500,
    messages=[{"role": "user", "content": prompt}],
)

summary = "".join(
    block.text for block in response.content if block.type == "text")
print(summary)

tokens_in = response.usage.input_tokens
tokens_out = response.usage.output_tokens
cost = tokens_in / 1_000_000 * 2 + tokens_out / 1_000_000 * 10
print(
    f"\n(Tokens: {tokens_in} in, {tokens_out} out. Approx cost: ${cost:.4f})")
