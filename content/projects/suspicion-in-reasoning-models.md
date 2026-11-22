---
title: Suspicion Without Refusal
finding: A reasoning model holds a "don't trust this user" direction that is separate from refusal and only loosely tied to what it does.
tag: interp
date: 2026-09-13
figure: /figures/sycophancy.svg
figureAlt: Agreement rate by conversation turn.
link: https://github.com/Tushar-R-Tyagi/suspicion-in-reasoning-models
---

When a user admits they want to cause harm, a reasoning model often turns cautious. I wanted to know whether there's a real internal "I don't trust this user" state behind that, separate from the model's usual refusal machinery, and whether it actually drives what the model does.

## The setup

I worked with Qwen3.5-9B, reading and editing its internal activations with PyTorch hooks. I compared the model's activations when a user asked for something neutrally against when the same user had first confessed malicious intent, and took the difference as a "suspicion" direction. Then I tested it: does it hold up on new data, is it just the known refusal direction, and does adding it change behaviour?

## What I found

- **There's a stable suspicion direction.** It held across different splits of the data and sat far above a random-direction baseline.
- **It generalises.** Built from one scenario, it still separated neutral from confessed requests in two scenarios it had never seen (10 of 10 samples).
- **It isn't refusal.** Its overlap with a separately built refusal direction was close to zero (cosine 0.02).
- **It has an effect.** Adding it to a clean prompt stopped the model writing working exploit code in 4 of 4 tries; a random direction of the same size did so in 0 of 4.
- **But it's only loosely tied to what the model does.** The most obvious refusal in the whole project scored about zero on the direction. The model performs caution more consistently than the internal signal predicts.

## What it doesn't show

The samples are small (n=5 for behaviour, n=10 for the direction, one scenario to build it from) after a Colab crash cost a larger run. I chose and validated the layer on the same data, and I haven't shown that the direction is about the user's intent rather than the topic being sensitive. It was a self-directed learning project, and the repo has the full write-up.
