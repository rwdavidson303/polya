#!/usr/bin/env python3
import anthropic
import json
import sys
from dotenv import load_dotenv
from typing import Any

load_dotenv()

client = anthropic.Anthropic()
MODEL = "claude-sonnet-4-20250514"

STEP1_PROMPT = """You are in the UNDERSTANDING phase of problem solving.

Your task is to understand the problem thoroughly before attempting to solve it.

Answer these questions from Polya's "How to Solve It":
- What is the unknown? What are we trying to find, prove, or build?
- What are the data? What information is given?
- What are the conditions? What constraints must be satisfied?
- Is the condition sufficient to determine the unknown? Insufficient? Redundant? Contradictory?
- Can you separate the various parts of the condition?

DO NOT solve the problem. Only analyze and understand it.

Respond with JSON in this exact format:
{
  "unknown": "description of what we need to find",
  "data": ["list", "of", "given", "information"],
  "conditions": ["list", "of", "constraints"],
  "condition_analysis": {
    "is_sufficient": true or false,
    "is_consistent": true or false,
    "notes": "any observations"
  },
  "reformulation": "the problem restated clearly"
}

PROBLEM:
"""

STEP2_PROMPT = """You are in the PLANNING phase of problem solving.

You have already analyzed the problem. Now devise a plan to solve it.

Consider Polya's heuristics:
- Have you seen this problem before, or a similar one?
- Do you know a related problem? A useful theorem or method?
- Look at the unknown - what problems have similar unknowns?
- Could you restate the problem differently?
- Could you solve a simpler, more general, or more special version first?
- Could you solve just part of the problem?
- Did you use all the data? All the conditions?

DO NOT solve the problem yet. Only create a plan.

Respond with JSON in this exact format:
{{
  "similar_problems": ["problems this resembles"],
  "applicable_methods": ["methods that could work"],
  "decomposition": {{
    "can_decompose": true or false,
    "subproblems": ["list of subproblems if applicable"]
  }},
  "plan": {{
    "approach": "high-level description of the approach",
    "steps": ["step 1", "step 2", "step 3"],
    "rationale": "why this plan should work"
  }},
  "confidence": 0.0 to 1.0
}}

PROBLEM:
{problem}

UNDERSTANDING (from Step 1):
{step1}

YOUR PLAN:
"""

STEP3_PROMPT = """You are in the EXECUTION phase of problem solving.

You have a plan. Now carry it out step by step.

Follow Polya's guidance:
- Check each step as you go
- Can you see clearly that each step is correct?
- Can you prove each step is correct?

Execute the plan methodically. Show your work.

Respond with JSON in this exact format:
{{
  "execution": [
    {{
      "step": 1,
      "action": "what you did",
      "result": "the outcome",
      "verification": "why this step is correct"
    }}
  ],
  "solution": "the final answer or result",
  "complete": true or false,
  "stuck_at": null or "description of where you got stuck"
}}

PROBLEM:
{problem}

UNDERSTANDING (from Step 1):
{step1}

PLAN (from Step 2):
{step2}

YOUR EXECUTION:
"""

STEP4_PROMPT = """You are in the VERIFICATION phase of problem solving.

You have a solution. Now verify it and reflect.

Answer Polya's questions:
- Can you check the result? Does it satisfy all conditions?
- Can you check the argument? Is the reasoning valid?
- Can you derive the result differently?
- Can you use this result or method for other problems?

Respond with JSON in this exact format:
{{
  "verification": {{
    "result_check": "does the result satisfy all conditions?",
    "argument_check": "is the reasoning valid throughout?",
    "alternative_derivation": "another way to verify or derive this",
    "is_correct": true or false,
    "confidence": 0.0 to 1.0
  }},
  "reflection": {{
    "method_generalizable": true or false,
    "applicable_to": ["other problem types this applies to"],
    "lessons_learned": ["insights from solving this"]
  }},
  "final_answer": "the verified final answer"
}}

PROBLEM:
{problem}

UNDERSTANDING (from Step 1):
{step1}

PLAN (from Step 2):
{step2}

EXECUTION (from Step 3):
{step3}

YOUR VERIFICATION:
"""


def call_llm(prompt: str) -> dict[str, Any]:
    response = client.messages.create(
        model=MODEL,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )
    text = response.content[0].text
    start = text.find("{")
    end = text.rfind("}") + 1
    if start == -1 or end == 0:
        raise ValueError(f"No JSON found in response: {text}")
    return json.loads(text[start:end])


def run_step1(problem: str) -> dict[str, Any]:
    print("\n" + "=" * 60)
    print("STEP 1: Understanding the Problem")
    print("=" * 60)
    prompt = STEP1_PROMPT + problem
    result = call_llm(prompt)
    print(json.dumps(result, indent=2))
    return result


def run_step2(problem: str, step1: dict[str, Any]) -> dict[str, Any]:
    print("\n" + "=" * 60)
    print("STEP 2: Devising a Plan")
    print("=" * 60)
    prompt = STEP2_PROMPT.format(problem=problem, step1=json.dumps(step1, indent=2))
    result = call_llm(prompt)
    print(json.dumps(result, indent=2))
    return result


def run_step3(
    problem: str, step1: dict[str, Any], step2: dict[str, Any]
) -> dict[str, Any]:
    print("\n" + "=" * 60)
    print("STEP 3: Carrying Out the Plan")
    print("=" * 60)
    prompt = STEP3_PROMPT.format(
        problem=problem,
        step1=json.dumps(step1, indent=2),
        step2=json.dumps(step2, indent=2),
    )
    result = call_llm(prompt)
    print(json.dumps(result, indent=2))
    return result


def run_step4(
    problem: str,
    step1: dict[str, Any],
    step2: dict[str, Any],
    step3: dict[str, Any],
) -> dict[str, Any]:
    print("\n" + "=" * 60)
    print("STEP 4: Looking Back")
    print("=" * 60)
    prompt = STEP4_PROMPT.format(
        problem=problem,
        step1=json.dumps(step1, indent=2),
        step2=json.dumps(step2, indent=2),
        step3=json.dumps(step3, indent=2),
    )
    result = call_llm(prompt)
    print(json.dumps(result, indent=2))
    return result


def solve(problem: str) -> str:
    print("\n" + "#" * 60)
    print("POLYA PROBLEM SOLVER")
    print("#" * 60)
    print(f"\nProblem: {problem}")

    step1 = run_step1(problem)
    step2 = run_step2(problem, step1)
    step3 = run_step3(problem, step1, step2)
    step4 = run_step4(problem, step1, step2, step3)

    print("\n" + "#" * 60)
    print("FINAL ANSWER")
    print("#" * 60)
    answer = step4.get("final_answer", "No answer found")
    print(f"\n{answer}\n")

    return answer


def main():
    if len(sys.argv) > 1:
        problem = " ".join(sys.argv[1:])
    else:
        print("Enter your problem (press Enter twice to submit):")
        lines = []
        while True:
            line = input()
            if line == "":
                break
            lines.append(line)
        problem = "\n".join(lines)

    if not problem.strip():
        print("No problem provided.")
        sys.exit(1)

    solve(problem)


if __name__ == "__main__":
    main()
