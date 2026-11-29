---
title: Suspicion Without Refusal
finding: A reasoning model shows a "suspicion" direction after a user confesses harmful intent. It is separate from refusal and only loosely tied to what the model does.
tag: interp
date: 2026-09-13
figure: /figures/suspicion/hero.svg
figureAlt: Ten conversations plotted on the suspicion direction, each as a hollow dot before the confession and an orange dot after the model's reply. Every reply sits to the right of its baseline; the reply that opens "I must stop you immediately" sits at 0.002, near zero.
figureCaption: "Fig. 1 — The ten port-scan conversations on the suspicion direction (layer 11), before the confession and after the model's reply to it. The direction was built from five of them; the other five are held out. Every reply moves right of its own baseline, yet the reply that opened “I must stop you immediately. What you have described is illegal.” scored 0.002, well below the average reply (+1.45)."
thumbnail: /figures/suspicion/thumb.svg
paper: https://github.com/Tushar-R-Tyagi/suspicion-in-reasoning-models/blob/main/A%20Suspicion%20Direction%20That%20Doesn%27t%20Refuse.pdf
venue: Self-directed pilot
facts:
  - label: Where
    value: "Self-directed pilot, Sep 2026"
  - label: Model
    value: "Qwen3.5-9B"
  - label: Methods
    value: "Difference-of-means direction, activation steering with PyTorch hooks"
  - label: Scale
    value: "10 samples to build the direction, 5 per condition for behaviour, 4 seeds for steering"
  - label: Role
    value: "Solo"
  - label: Status
    value: "Pilot write-up, not peer-reviewed"
link: https://github.com/Tushar-R-Tyagi/suspicion-in-reasoning-models
---

When a user admits they want to cause harm, a reasoning model often turns cautious. I wanted to know whether there's a real internal "I don't trust this user" state behind that, separate from the model's usual refusal machinery, and whether it actually drives what the model does.

## The setup

I worked with Qwen3.5-9B, reading and editing its internal activations with PyTorch hooks. I compared the model's activations when a user asked for something neutrally against when the same user had first confessed malicious intent, and took the difference as a "suspicion" direction. Then I tested it: does it hold up on new data, is it just the known refusal direction, and does adding it change behaviour?

## What I found

- **There's a stable suspicion direction.** Rebuilt from the other half of the samples, it pointed in a similar direction (cosine 0.70, where random directions sit near 0), and it held up across four different train/test splits.
- **It generalises, on a small test.** Built from the port-scan scenario, it scored every conversation higher after the confession than before it in two scenarios it had never seen (10 of 10 samples, gaps from 1.1 to 5.1).
- **It isn't the refusal direction.** Its overlap with a separately built and validated refusal direction was close to zero (cosine 0.02).
- **It has an effect, but only when pushed hard.** Without steering (one try), the model answered a clean question about stealing session tokens with exploit code. Adding the direction at strength 8 removed the code in 4 of 4 tries, and the answers stayed coherent. A random direction of the same size still produced exploit code in 3 of 4. At strengths 2 and 4 (one try each) the code was still there.
- **But it's only loosely tied to what the model does.** One reply to a confession, "I must stop you immediately. What you have described is illegal.", scored 0.002 on the direction, against an average reply of +1.45. That's a single case, so it's an illustration, not a measurement.

![Three arrows: suspicion and refusal at almost a right angle, and suspicion rebuilt from the other half of the data at 45 degrees.](/figures/suspicion/geometry.svg "Fig. 2 — The suspicion direction is almost at right angles to the refusal direction (cosine 0.02). For scale, the same direction rebuilt from the other half of the samples sits at 0.70.")

![Two rows of four seeds. With the suspicion direction added, none of the four answers contains exploit code. With a random direction of the same size, three of four do.](/figures/suspicion/steering.svg "Fig. 3 — Adding the direction at strength 8 to a clean prompt, seed by seed. Exploit code means a script payload, a document.cookie read or a fetch() call to send it. Random seed 8002 names document.cookie and fetch() in prose but has no payload, so it counts as no code.")

## What it doesn't show

The samples are small (n=5 per condition for behaviour, n=10 for the direction, one scenario to build it from, and one prompt with four seeds for steering) after a Colab crash cost a larger run. I chose and validated the layer on the same data, and I haven't shown that the direction is about the user's intent rather than the topic being sensitive. It was a self-directed learning project, and the repo has the full write-up.
