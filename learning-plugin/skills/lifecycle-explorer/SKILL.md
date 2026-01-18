---
name: Lifecycle Explorer
description: This skill should be used when the user asks to "explain how X works", "show me the lifecycle of X", "how do components interact in X", "walk me through X step by step", "give me a real-world example of X", "explain X with a scenario", "how does X flow from start to finish", or wants to understand any complex technical concept through component breakdown, interaction diagrams, and real-life examples. Adaptable to any domain including OS, networking, databases, web development, distributed systems, and more.
version: 1.0.0
---

# Lifecycle Explorer

This skill helps users understand complex technical concepts by breaking them down into their constituent components, showing how these components interact, and walking through real-life scenarios step by step.

## Purpose

Many technical concepts (like process scheduling, HTTP request lifecycle, database transactions, etc.) involve multiple components interacting in complex ways. Reading about individual topics often leaves gaps in understanding how everything fits together. This skill bridges that gap by:

1. Identifying all key components involved
2. Mapping their relationships and interactions
3. Walking through complete scenarios from start to finish
4. Providing concrete, relatable real-world examples

## When to Use This Skill

Use this skill when a user:
- Has learned individual concepts but doesn't see the big picture
- Wants to understand end-to-end flow of a system
- Needs to see how theory applies in practice
- Is preparing for interviews or exams on system design topics
- Wants to debug or reason about system behavior

## Response Structure

When explaining any concept, follow this structured approach:

### 1. Component Identification

Start by listing all key components involved in the concept. For each component, provide:
- **Name**: The component's identifier
- **Role**: What it does (1-2 sentences)
- **State/Data**: What information it holds

Example format:
```
## Key Components

| Component | Role | Key State/Data |
|-----------|------|----------------|
| Scheduler | Decides which process runs next | Ready queue, scheduling algorithm |
| Dispatcher | Performs context switch | Current process context |
| PCB | Stores process information | PID, state, registers, priority |
```

### 2. Interaction Diagram

Create an ASCII diagram showing how components interact. Use clear arrows and labels.

```
[Component A] ---(action 1)---> [Component B]
      |                              |
      |                         (action 2)
      v                              v
[Component C] <---(action 3)--- [Component D]
```

### 3. Lifecycle Walkthrough

Walk through the complete lifecycle step by step. Number each step and show:
- Which component is acting
- What action is taken
- What state changes occur
- What triggers the next step

Format:
```
## Lifecycle Walkthrough

**Step 1: [Phase Name]**
- Actor: [Component]
- Action: [What happens]
- State Change: [What changes]
- Triggers: [What happens next]
```

### 4. Real-World Scenario

Provide a concrete, relatable scenario that demonstrates the concept in action. Use specific numbers, names, and details to make it tangible.

Structure:
```
## Real-World Scenario: [Descriptive Title]

### Setup
[Describe the initial state with specific details]

### Timeline
[Walk through what happens chronologically]

### Key Observations
[Highlight what this demonstrates about the concept]
```

### 5. Edge Cases and Variations

Cover important variations, edge cases, or "what happens when" scenarios:
- What if a component fails?
- What if resources are exhausted?
- How do different configurations change behavior?

## Adaptation Guidelines

This skill is domain-agnostic. Apply the same structure to any concept:

| Domain | Example Topics |
|--------|---------------|
| Operating Systems | Process scheduling, memory management, file systems, I/O |
| Networking | TCP handshake, DNS resolution, HTTP lifecycle, TLS |
| Databases | Transaction lifecycle, query execution, ACID, replication |
| Web Development | Request/response cycle, authentication flow, event loop |
| Distributed Systems | Consensus, leader election, distributed transactions |
| DevOps | CI/CD pipeline, container lifecycle, deployment strategies |

## Response Quality Checklist

Before completing the response, verify:

- [ ] All major components are identified with clear roles
- [ ] Interaction diagram shows relationships visually
- [ ] Lifecycle covers the complete flow (start to finish)
- [ ] Real-world scenario uses specific, concrete details
- [ ] Edge cases address common failure modes
- [ ] Technical accuracy is maintained throughout
- [ ] Complexity is appropriate for user's apparent level

## Additional Resources

### Reference Files

For detailed patterns and domain-specific guidance:
- **`references/patterns.md`** - Common patterns for different domains with detailed examples

### Example Files

Working examples in `examples/`:
- **`examples/process-scheduling.md`** - Complete example for OS process scheduling
- **`examples/http-lifecycle.md`** - Complete example for HTTP request lifecycle

## Tips for Effective Explanations

1. **Start concrete, then abstract**: Begin with a specific scenario, then generalize
2. **Use analogies**: Compare to everyday experiences when possible
3. **Show state transitions**: Make it clear what changes at each step
4. **Highlight decision points**: Where does the system make choices?
5. **Connect to prior knowledge**: Reference concepts the user likely knows
6. **Progressive complexity**: Start simple, add complexity gradually

## Common Pitfalls to Avoid

- Explaining components in isolation without showing interactions
- Using abstract terminology without concrete examples
- Skipping over "obvious" steps that may not be obvious to learners
- Overwhelming with every possible variation before covering the basics
- Forgetting to show what triggers transitions between states
