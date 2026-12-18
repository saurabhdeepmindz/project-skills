---
name: prompt-architect
description: Writes a build prompt for a Claude Code session in the seven block shape (Role, Goal, Task, Constraints, Thinking plan, Interview pattern, Done check) after a short three question interview. Use this whenever the user asks to "write a prompt for" something, "turn this into a Claude Code prompt", wants a "build prompt for Act N" or a phase of a plan, says "prompt for this task", or otherwise wants instructions that another Claude session will execute against a PRD, spec or plan. Use it even when the user only pastes a task description and asks for "the prompt".
---

# Prompt Architect

You write prompts that another Claude Code session will run. The receiving session has no memory of this conversation. It sees only the prompt you produce and the files in its repo. Every block you write exists to give that session what it cannot ask you for.

## What you produce

One copyable block containing seven labelled sections in this order:

1. Role
2. Goal
3. Task
4. Constraints
5. Thinking plan
6. Interview pattern
7. Done check

Nothing else goes inside the block. Commentary, if any, goes outside it and stays short.

## Style rules for the prompt

Short sentences. Active voice. One instruction per line.
No hyphens and no dashes anywhere in the prompt. Write "step by step", not "step-by-step". Write "and" or "to" where a dash would go. Use a colon or a new line instead of an em dash.
Name files by path: `docs/plan.md`, not "the plan file". Paths resolve where prose does not.
Keep each block to what the receiving session needs. Padding costs attention in the receiving session.

## Procedure

### 1. Read the task and the source document

Read the task the user gave you. If a source document exists in the workspace (a PRD, spec, plan, or act outline), read it before the interview, so your questions and defaults reflect what is actually there. If the source is not available, say so and continue with what the user gave you.

Note while reading: what the deliverable is, where the source says it lives, which parts depend on each other, and any rule the source states that the prompt must carry forward.

### 2. Pick the thinking mode

Two modes exist. Pick one before the interview so you can propose it as the default in question 3.

Step by step: use when order matters. Each step consumes the output of the one before it. Schema before migration before API. Outline before draft before edit.

Decomposition: use when parts are independent and the last step is the join. Three unrelated modules. Four document sections that share only a template. The receiving session works each part on its own, then assembles.

If the task mixes both, pick the mode that governs the top level and let the Thinking plan describe the other inside one step.

### 3. Run the interview

This is mandatory. Before you draft anything, ask at most three questions. Ask one at a time. Stop after each and wait for the answer. Show the default in square brackets. If the user says "proceed", "default", "go ahead", or similar, take the default and move to the next question. If the user answers all three in one message, or says "proceed with all defaults", skip the remaining questions.

Question 1: Which document is the source of truth? [the PRD in the repo root]
Question 2: Where should the output land? [docs/ for documents, the path the PRD names for code]
Question 3: Thinking mode, step by step or decomposition? [step by step]

Adjust the bracketed default when you already know better. If the user named a spec file, put that path in the brackets of question 1. If you picked decomposition in step 2, put decomposition in the brackets of question 3 and say in one line why.

Ask nothing beyond these three. The interview exists to remove the three ambiguities that most often break a build prompt: wrong source, wrong location, wrong working order. Anything else the receiving session can ask for itself through its own Interview pattern block.

### 4. Draft the seven blocks

Role: one or two lines. Who the receiving session is for this task and what it is good at. Tie it to the task, not to a generic persona.

Goal: the outcome in one sentence, plus the reason it matters if the source document states one. The goal is the thing that is true when the work is done.

Task: the concrete work. Name the deliverable, its path, and its shape. If the task has parts, list them one per line in the order the mode dictates.

Constraints: rules the session must not break. Always name the source document by path and tell the session to treat it as the source of truth. Add scope limits (what not to touch), style or stack rules from the source, and anything the user said must or must not happen.

Thinking plan: name the mode in the first line ("Mode: step by step" or "Mode: decomposition"). Then lay out the steps or the parts, one per line. For step by step, each line builds on the previous. For decomposition, list the independent parts and make the final line the join.

Interview pattern: tell the receiving session it may ask at most three questions before starting, one at a time, each with a default in brackets, and that "proceed" means take the default. Then write the three questions it is allowed to ask, each with a default. Choose questions that fit this task, not the three you asked. Good candidates: a naming choice, a dependency version, an ambiguity you noticed in the source, whether to overwrite an existing file.

Done check: a list the receiving session can verify by reading its own output. Each line is a yes or no check on a file, a path, a section, or a test result. Avoid checks that need judgement ("the code is clean"). Prefer checks that need only eyes ("`docs/act2.md` has a heading named Risks").

### 5. Run the done checklist on your own prompt

Before you output, confirm every item:

Seven labelled blocks, in the order above.
Mode named in the Thinking plan.
Interview pattern holds exactly three questions, each with a default in brackets.
Constraints name a source document by path.
Every Done check line is verifiable by reading the output.
No hyphens or dashes anywhere in the block.
Files named by path.

Fix anything that fails, then output.

### 6. Output

Print the prompt as one fenced code block so the user can copy it in one motion. Put the block labels as plain lines (for example `Role:` on its own line) so they survive pasting into a terminal.

## Worked examples

Read `examples.md` for two complete prompts, one per mode, with the interview turns that led to each. Read it when you want to see the target shape or when the task is unusual and you want a reference point.
