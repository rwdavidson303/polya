# Polya Problem-Solving Bot Architecture

A structured approach to LLM-based problem solving using George Polya's "How to Solve It" methodology.

![Polya CLI](docs/terminal_screenshot.png)

## Overview

Polya's four steps represent distinct cognitive modes:

| Step | Mode | Purpose |
|------|------|---------|
| 1. Understanding | Analytical/receptive | Break down the problem space |
| 2. Devising a Plan | Creative/associative | Find connections, analogies, approaches |
| 3. Carrying Out | Methodical/executive | Disciplined step-by-step execution |
| 4. Looking Back | Reflective/evaluative | Verification and generalization |

## Simple Architecture (Current)

```
User Problem → Step 1 → Step 2 → Step 3 → Step 4 → Final Answer
                 ↓         ↓         ↓         ↓
            [JSON]    [JSON]    [JSON]    [JSON]
```

Each step:
1. Receives the original problem + all prior step outputs
2. Follows step-specific Polya prompts
3. Returns structured JSON
4. Feeds forward to the next step

## Step Specifications

### Step 1: Understanding the Problem

**Polya's Questions:**
- What is the unknown?
- What are the data?
- What is the condition?
- Is the condition sufficient/insufficient/redundant/contradictory?
- Can you separate the parts of the condition?

**Output Schema:**
```json
{
  "unknown": "what we're trying to find/prove/build",
  "data": ["given information item 1", "given information item 2"],
  "conditions": ["constraint 1", "constraint 2"],
  "condition_analysis": {
    "is_sufficient": true,
    "is_consistent": true,
    "notes": "observations about the problem structure"
  },
  "reformulation": "problem restated in clearer terms"
}
```

### Step 2: Devising a Plan

**Polya's Heuristics:**
- Have you seen it before? Similar problems?
- Do you know a related problem or useful theorem?
- Look at the unknown - what problems have similar unknowns?
- Could you restate the problem?
- Could you solve a simpler/more general/more special version?
- Could you solve part of it?
- Did you use all the data?

**Output Schema:**
```json
{
  "similar_problems": ["this resembles X", "related to Y"],
  "applicable_methods": ["method 1", "method 2"],
  "decomposition": {
    "can_decompose": true,
    "subproblems": ["subproblem 1", "subproblem 2"]
  },
  "simplifications": ["simpler version 1"],
  "plan": {
    "approach": "high-level description",
    "steps": ["step 1", "step 2", "step 3"],
    "rationale": "why this should work"
  },
  "confidence": 0.8,
  "alternative_plans": ["backup approach if main plan fails"]
}
```

### Step 3: Carrying Out the Plan

**Polya's Guidance:**
- Check each step
- Can you see clearly that each step is correct?
- Can you prove it is correct?

**Output Schema:**
```json
{
  "execution": [
    {
      "step": 1,
      "action": "what was done",
      "result": "outcome",
      "verification": "why this step is correct"
    }
  ],
  "solution": "the answer/result",
  "complete": true,
  "stuck_at": null
}
```

### Step 4: Looking Back

**Polya's Questions:**
- Can you check the result?
- Can you check the argument?
- Can you derive the result differently?
- Can you use the result or method for other problems?

**Output Schema:**
```json
{
  "verification": {
    "result_check": "does result satisfy conditions?",
    "argument_check": "is reasoning valid?",
    "alternative_derivation": "another way to verify",
    "is_correct": true,
    "confidence": 0.9
  },
  "reflection": {
    "method_generalizable": true,
    "applicable_to": ["other problem types"],
    "lessons_learned": ["insights gained"]
  },
  "final_answer": "the verified answer"
}
```

## Sophisticated Architecture (Future)

### Backtracking Pipeline

```
Problem → Step 1 → Step 2 → Step 3 → Step 4 → Answer
                     ↑         ↑         |
                     |_________|_________|
                        (if verification fails)
```

Step 4 can return a recommendation:
- `ACCEPT` - Solution verified, return answer
- `RETRY_FROM_PLAN` - Plan was flawed, go back to Step 2
- `RETRY_FROM_EXECUTE` - Execution error, go back to Step 3

Implementation requires:
- Maximum retry limit (e.g., 3 iterations)
- Passing failure context to retry steps
- Tracking what was already tried

### Confidence-Based Routing

```python
if step2.confidence < 0.5:
    step2 = retry_step2_with_hints(step1)

if step4.confidence < 0.7:
    return solve_with_backtracking(problem)
```

### Sub-Step Decomposition for Step 2

Step 2 is the richest step. It can be broken into sub-calls:

```
Step 2a: Recognition (have you seen this before?)
Step 2b: Analogy (related problems with similar unknowns?)
Step 2c: Decomposition (can you solve parts?)
Step 2d: Simplification (easier related problems?)
Step 2e: Synthesis (formulate the plan)
```

### Agent-Based Architecture

Instead of a fixed pipeline, use an agent with tools:

```python
tools = [
    understand_problem,
    devise_plan,
    execute_plan,
    verify_solution,
    backtrack_to_step,
    request_clarification
]

agent.solve(problem)  # Agent decides tool order
```

Pros:
- Maximum flexibility
- Adapts to problem complexity
- Natural iteration

Cons:
- Less predictable
- Higher token usage
- More complex to debug

### Meta-Agent Orchestration

A meta-agent manages state transitions:

```
States: UNDERSTAND → PLAN → EXECUTE → VERIFY → COMPLETE
                ↑       ↑       ↑
                └───────┴───────┘ (backtrack transitions)
```

The meta-agent:
- Evaluates each step's output
- Decides whether to proceed or backtrack
- Manages iteration limits
- Handles stuck states

## Token Usage Estimates

| Step | Input Tokens | Output Tokens |
|------|-------------|---------------|
| 1 | ~500 | ~300 |
| 2 | ~1000 | ~500 |
| 3 | ~1500 | ~500 |
| 4 | ~2000 | ~300 |
| **Total** | - | **~5100** |

With backtracking: multiply by iteration count.

## Error Handling

| Error Type | Strategy |
|------------|----------|
| API error | Retry with exponential backoff |
| JSON parse error | Retry with stricter format prompt |
| Stuck in loop | Maximum iteration limit |
| Low confidence | Report uncertainty to user |
| Contradictory conditions | Detect in Step 1, report early |

## Prompt Engineering Guidelines

Each step prompt should:

1. **State the phase** - "You are in the UNDERSTANDING phase"
2. **Provide Polya's questions** - The specific questions for that step
3. **Require JSON output** - Strict schema adherence
4. **Prevent rushing** - "Do not solve the problem yet, only understand it"
5. **Include examples** - Few-shot examples improve reliability

## Future Enhancements

- [ ] Backtracking on verification failure
- [ ] Confidence thresholds for automatic retry
- [ ] Step 2 sub-decomposition
- [ ] Streaming outputs for visibility
- [ ] Caching step outputs for retry scenarios
- [ ] Model selection per step (fast vs powerful)
- [ ] Web UI for interactive problem solving
- [ ] Problem type detection for specialized prompts
- [ ] Memory/retrieval of past similar problems
