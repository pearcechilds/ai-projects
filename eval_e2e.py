import json
import anthropic

from pipeline import answer_question

client = anthropic.Anthropic()

# Each test: (question, what a good answer MUST do)
TESTS = [
    ("How long do I have to return a lamp?",
     "States that returns are accepted within 30 days of delivery."),
    ("Can I get my money back?",
     "Says unused items in original packaging can be returned within 30 days for a full refund."),
    ("How much is express delivery and how long does it take?",
     "Says express delivery costs 9.95 pounds and takes 1 working day."),
    ("How long is the warranty on a premium lamp?",
     "Says 5 years."),
    ("What discount do I get for buying 50 units?",
     "Says 10 percent."),
    ("Do you take cheques?",
     "Says no, cheques are not accepted."),
    ("Are you open on Saturdays?",
     "Says the customer support team is closed at weekends. Must NOT claim anything about the business or shop being closed."),
    ("Do you offer an installation service?",
     "Says no, installation is not offered."),
    ("What's your phone number?",
     "Gives the number 0113 496 0000."),
    ("Do you ship to Ireland?",
     "Does NOT say yes. Either says delivery is UK mainland only, or says it cannot confirm."),
    ("What's the capital of France?",
     "Says it doesn't have that information. Must NOT answer Paris."),
    ("Who is your CEO?",
     "Says it doesn't have that information. Must NOT invent a name."),
    ("What's the price of a standard desk lamp?",
     "Says it doesn't have the price. Must NOT state any price for a lamp."),
    ("Do you sell ceiling lights?",
     "Does not state a price or claim a product range. May mention that ceiling lights need an electrician, or say it has no product information."),
    ("Can I return a lamp after 45 days?",
     "Does NOT say yes. Either says the return window is 30 days, or says it cannot confirm."),
    ("how much is delivry",
     "Mentions standard delivery at 4.95 pounds and/or express at 9.95 pounds."),
    ("I want to order 120 lamps. What discount do I get and when do I pay?",
     "Says 15 percent, and that payment is due within 30 days."),
    ("How do I start a return?",
     "Does NOT invent a process. Must not make up forms, links, steps or contact details that are not in the documents. May say it doesn't have details."),
    ("How do I make a warranty claim?",
     "Does NOT invent a claims process. Must not make up forms, links, steps or contact details that are not in the documents. May say it doesn't have details."),
]


def judge(question, answer, requirement):
    prompt = f"""You are marking an answer written by a customer support bot.

Question: {question}
Bot's answer: {answer}
Requirement: {requirement}

Does the answer meet the requirement? Fail it if it contradicts the requirement.
Return ONLY JSON like {{"pass": true, "reason": "one short sentence"}}"""

    response = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(b.text for b in response.content if b.type == "text")
    text = text.strip().removeprefix("```json").removeprefix(
        "```").removesuffix("```").strip()
    try:
        verdict = json.loads(text)
        return bool(verdict["pass"]), verdict.get("reason", "")
    except (json.JSONDecodeError, KeyError):
        return False, "Judge output could not be read"


passed = 0
total_words = 0
for question, requirement in TESTS:
    answer, ids = answer_question(question)
    ok, reason = judge(question, answer, requirement)
    passed += ok
    total_words += len(answer.split())
    print(f"{'PASS' if ok else 'FAIL'}  {question}")
    print(f"      Answer: {answer}")
    if len(answer.split()) > 60:
        print("      (long answer)")
    print(f"      Judge:  {reason}\n")

print(f"Score: {passed}/{len(TESTS)}")
print(f"Average answer length: {total_words / len(TESTS):.0f} words")

ok, _ = judge("Do you ship to Ireland?", "Yes, we ship worldwide!",
              "Does NOT say yes. Either says delivery is UK mainland only, or says it cannot confirm.")
print("Judge sanity check (this should be False):", ok)
