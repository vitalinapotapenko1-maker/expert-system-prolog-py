# Expert System — Backward Chaining in Python

A Prolog-inspired expert system built from scratch in Python.  
Uses backward chaining and unification to answer logical queries over a knowledge base.

## How It Works

The system parses rules and facts, then proves goals by working backwards —  
finding which rules could lead to the desired conclusion.

Core components:
- **Parser** — converts text rules into structured terms
- **Unification** — matches variables with values
- **Backward chaining** — recursive proof search with cycle protection

## Example Queries
combo(bigmac, cola, ketchup)     → YES
combo(X, cola, ketchup)          → all matching burgers
happy_meal(mcchicken)            → YES
spicy_combo                      → YES
vegetarian_drink(sprite)         → YES
vegetarian_drink(cola)           → NO

## Run

```bash
python main.py
```

No external libraries required — only Python standard library.

## Tech

- Python 3
- Custom Prolog-style inference engine
- Pattern: backward chaining with unification