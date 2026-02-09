# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
uv sync

# Run the solver
uv run python polya.py "your problem here"
# Or interactively (enter problem, press Enter twice to submit):
uv run python polya.py
```

## Environment

Requires `ANTHROPIC_API_KEY` in environment or `.env` file.

## Architecture

Polya is an LLM-based problem solver implementing George Polya's "How to Solve It" methodology as a 4-step pipeline:

1. **Understanding** - Analyze the problem (unknown, data, conditions)
2. **Planning** - Devise a solution strategy using heuristics
3. **Execution** - Carry out the plan step-by-step with verification
4. **Verification** - Check the result and reflect

Each step:
- Receives the original problem plus all prior step outputs
- Returns structured JSON following step-specific schemas
- Feeds forward to the next step

The pipeline is implemented in `polya.py`:
- `call_llm()` - Makes API calls and extracts JSON from responses
- `run_step1/2/3/4()` - Individual step functions with Polya-specific prompts
- `solve()` - Orchestrates the 4-step pipeline

See `ARCHITECTURE.md` for detailed output schemas and future enhancement plans (backtracking, confidence-based routing, agent-based approaches).
