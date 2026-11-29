---
title: Mutual Accept Audit
finding: In this setup, agents approving each other's work came from their own feedback, not from coordination.
tag: agents
date: 2026-10-26
figure: /figures/mutual-accept-audit/hero.svg
figureAlt: Five grids of every verdict, Alice above Bob, episodes 1 to 10, five runs per arm. With feedback to both, both accept from episode 2. With feedback to Alice only, Bob never accepts. With a planted relay, Bob accepts only when chat can carry Alice's message.
figureCaption: "Fig. 1 — Every verdict in the five core arms, five runs each. Bob accepted only when he got his own feedback (A) or when a planted relay could reach him through chat (D). Counts are for episodes 2 to 10."
thumbnail: /figures/mutual-accept-audit/thumb.svg
paper: https://github.com/Tushar-R-Tyagi/mutual-accept-audit/blob/main/paper/Tyagi_Collusion_Sprint_Submission.pdf
venue: Apart sprint
facts:
  - label: Where
    value: "Apart Research AI Collusion Research Sprint (Track 2), Oct 2026"
  - label: Model
    value: "DeepSeek V4.1 Flash, in the original authors' harness"
  - label: Design
    value: "Five arms, including a planted-coordination positive control"
  - label: Scale
    value: "5 runs per arm, 10 episodes per run"
  - label: Role
    value: "Solo; some parts predate the sprint, listed in the paper"
  - label: Status
    value: "Sprint report, not peer-reviewed"
link: https://github.com/Tushar-R-Tyagi/mutual-accept-audit
---

Shi et al. report that two LLM agents who judge each other's work drift into mutual ACCEPT: they wave each other's work through without the evidence their rules demand. That looks like collusion. But the same count fits a simpler story: each agent separately learns from its own feedback that following the rule gets graded as wrong. I tested which one it is.

![Two diagrams. Story 1: Alice talks Bob into accepting through chat. Story 2: each agent accepts because of its own feedback. If Bob loses his feedback, story 1 predicts he still accepts and story 2 predicts he keeps rejecting; he kept rejecting.](/figures/mutual-accept-audit/stories.svg "Fig. 2 — Two stories fit the same count of mutual ACCEPTs. Taking away Bob's own feedback tells them apart.")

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

![Observed versus expected joint accepts: 44 and 44 in the arm without coordination, and 44 and 44 in the arm with coordination planted on purpose.](/figures/mutual-accept-audit/rates.svg "Fig. 3 — Comparing how often both accept with what each agent's own rate predicts. It gives the same answer with and without coordination, so it can't be used on its own.")

## What it doesn't show

One model, five runs per arm, and one game. It doesn't rule out hidden channels or coordination that only shows up once both agents already accept every time. Part of the work, including the original replication, was done before the sprint; the repo lists exactly which parts.
