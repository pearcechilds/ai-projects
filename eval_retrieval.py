from retrieval import find_relevant_llm as find_relevant
# Each test: (question, the source number that SHOULD be found, or None if
# the answer isn't in the documents at all)
TESTS = [
    ("How long do I have to return a lamp?", 1),
    ("Can I get my money back?", 1),
    ("Can I send an item back?", 1),
    ("How much is express delivery?", 2),
    ("Do you ship to Scotland?", 2),
    ("How long is the warranty on a premium lamp?", 3),
    ("Is my lamp covered if it breaks?", 3),
    ("Do you do discounts for large orders?", 4),
    ("What discount do I get for buying 50 units?", 4),
    ("Are you open on Saturdays?", 5),
    ("What time does support close?", 5),
    ("Do you take PayPal?", 6),
    ("Do I need an electrician?", 7),
    ("What's your phone number?", 8),
    ("Where is your head office?", 8),
    ("What's the capital of France?", None),
    # answer is "no", but chunk 6 still holds it
    ("Can I pay by cheque?", 6),
    # delivery chunk is relevant; Ireland isn't mentioned
    ("Do you ship to Ireland?", 2),
    ("how much is delivry", 2),                     # typo
    ("I want to buy 100 lamps, what's the price and when would I pay?", 4),  # bulk chunk
    # sounds relevant; not covered, except one mention in chunk 7
    ("Do you sell ceiling lights?", None),
    ("Who is the CEO?", None),                      # out of scope
]

passed = 0
for question, expected in TESTS:
    found = [i + 1 for i in find_relevant(question)]
    ok = (expected in found) if expected is not None else (found == [])
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  {question}  (expected {expected}, got {found})")

print(f"\nScore: {passed}/{len(TESTS)}")
