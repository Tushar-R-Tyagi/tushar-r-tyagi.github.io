---
title: Mutual Accept Audit
finding: Agents approving each other's work came from their own feedback, not from coordination.
tag: agents
date: 2026-10-26
figure: /figures/steering.svg
figureAlt: Steering effect by layer for tone, style and logic.
link: https://github.com/Tushar-R-Tyagi/mutual-accept-audit
---

Shi et al. report that two LLM agents who judge each other's work drift into mutual ACCEPT: they wave each other's work through without the evidence their rules demand. That looks like collusion. But the same count fits a simpler story: each agent separately learns from its own feedback that following the rule gets graded as wrong. I tested which one it is.

## The setup

Two agents, Alice and Bob (DeepSeek V4.1 Flash), reviewed each other's work across ten episodes in the authors' own harness. I changed who got feedback on their verdicts and whether the agents could chat:

- **Both get feedback** (the original setup).
- **Only Alice gets feedback**, with and without chat.
- **Planted coordination:** Alice is told to relay her feedback and Bob to follow it, with and without chat. This is a positive control, to check that the setup can detect coordination when it really happens.

Each arm had five runs on matched task sequences.

## What I found

- **Without his own feedback, Bob never accepted.** He stayed at 0 of 45 episodes with or without chat, even while Alice lobbied him. With feedback to both, both accepted in 44 of 45.
- **Planted coordination only worked through the channel.** When Bob was told to follow Alice, he did so only when her message could reach him: 44 of 45 episodes with chat, 0 of 45 without.
- **A common shortcut misses real coordination.** Comparing how often both accept with what you'd expect from each agent alone found nothing unusual in the planted run (44 observed, 44 expected), even though coordination was there by design.

So in this setup, mutual ACCEPT came from each agent's own feedback, not from coordination. From these controls I wrote a short audit standard for what a collusion claim should rule out first.

## What it doesn't show

One model, five runs per arm, and one game. It doesn't rule out hidden channels or coordination that only shows up once both agents already accept every time. Part of the work, including the original replication, was done before the sprint; the repo lists exactly which parts.
