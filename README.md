# AI Projects

A collection of small projects built while learning to develop applications with the Claude API. Each script is a self-contained example of a pattern used in real AI products.

## Projects

| File | What it does |
|------|--------------|
| `hello.py` | The simplest possible API call: sends one prompt to Claude and prints the reply. |
| `chatbot.py` | A command-line chatbot that remembers the conversation by resending the message history on every turn. Uses a system prompt to set its behaviour. |
| `extract.py` | Turns a messy email into structured JSON (name, company, items, delivery details, urgency), then does arithmetic on the result to show the output is usable data. |
| `summarise.py` | Reads a text file (`notes.txt`), summarises it into an overview, key points and action items, and prints the token usage and estimated cost of the request. |

## What I learned

- Calling a model API and handling the response
- System prompts and conversation memory
- Getting reliable structured output (JSON) from a model
- Reading input from files
- Tracking token usage and cost per request

## Setup

1. Install Python 3.10 or newer.
2. Create and activate a virtual environment:
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```
3. Install the SDK:
   ```
   pip install anthropic
   ```
4. Get an API key from the Claude Console and store it as an environment variable (never put it in the code or commit it to Git):
   ```
   export ANTHROPIC_API_KEY="your-key-here"
   ```

## Running the scripts

```
python3 hello.py
python3 chatbot.py
python3 extract.py
python3 summarise.py
```

`summarise.py` reads from `notes.txt`, so edit that file to summarise your own text.

## Notes

- Costs are small (fractions of a penny per request on Claude Sonnet 5.5), but they grow with longer inputs and longer outputs.
- API keys are kept out of the repository. The `.gitignore` excludes the virtual environment and any `.env` file.