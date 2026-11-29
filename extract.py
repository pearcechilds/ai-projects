import json
import anthropic

client = anthropic.Anthropic()

email = """
Hi, this is Sarah Jenkins from Brightway Ltd. We'd like to order 40 of the
standard desk lamps and 15 of the premium ones. Please deliver to
12 Mill Lane, Leeds LS1 4AB by 14 December. My number is 07700 900123.
Invoice to accounts@brightway.example please. Thanks!
"""

prompt = f"""Extract the details from this email and return ONLY valid JSON
with these keys: name, company, items (a list of objects with product and
quantity), delivery_address, delivery_date, phone, invoice_email, urgent.
Use null for anything that is missing.
urgent should be true if the email asks for fast or rushed delivery, otherwise false.

Email:
{email}"""

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1500,
    messages=[{"role": "user", "content": prompt}],
)

text = "".join(
    block.text for block in response.content if block.type == "text")
text = text.strip().removeprefix("```json").removeprefix(
    "```").removesuffix("```").strip()

data = json.loads(text)
print(json.dumps(data, indent=2))
print("Total items ordered:", sum(item["quantity"] for item in data["items"]))
