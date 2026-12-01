---
title: It takes how much you give it (My productivity framework)
date: 2026-12-01
tags: []
---

I was once struggling to get anything done while preparing for my advanced calculus exam. After drifting for hours, I decided to just kill the root once and for all, and researched a little bit as to why I'm actually as ready as one could be and my mind is still wandering. And then I stumbled on a principle called **Parkinson's Law**.

## Parkinson's Law

Basically, the law states that *a task takes as much time to finish as you allow it to*. Counter? Just **timebox** your task: write exactly what you're going to do in a session and how long that session is going to be.

I got a little fired up and put the concept immediately to test. First entry: *14:00–14:45, two problems from section 2.3 of the Calculus 2 workbook.*

And to my surprise, it *actually worked*. Then I went out for 10 minutes to reset, planned the next bout, and attacked. Long story short, I had four very productive sessions, and after a long time, I was actually satisfied with the work done that day.

I found one of my handwritten plans (if you're wondering, that's German).

<figure class="fig fig--narrow">
  <div class="fig__frame"><img src="/figures/productivity/handwritten-plan.jpg" alt="A handwritten plan on squared paper dated 23.02.2026, with four bouts labelled B-1 to B-4. Each has a time slot and an outcome in German, such as answering all emails or two to three old exam problems, and a tick box marked ja (yes) or halb (half)." width="900" height="1200" loading="lazy" /></div>
  <figcaption>Four bouts in one afternoon. Each says exactly what “done” means, and the box on the left says whether it happened: <em>ja</em> (yes) or <em>halb</em> (half).</figcaption>
</figure>

## Writing down what "done" means

But there is something interesting here. The next day, when I sat in the library again to study, the thing that made me really happy was that I knew *exactly* what I did yesterday. Because I was documenting those bouts, I had written down exactly what I was going to do in each one. Not how much, not how hard, **exactly what "done" looked like** for the previous day.

For me, that is a better metric to track one's productivity: how many problems, how many pages, how many sections of a book I read.

## Why it works

So I researched a little bit more to see if I could make a proper system around it. Turns out there's more behind it than Parkinson's Law. Writing down the outcome before you start is what psychologists call an **implementation intention**. Stopping hard when the timer ends uses the **Zeigarnik effect**: unfinished tasks stay in your head and pull you into the next bout. And reviewing every bout trains you to plan better next time. And then an idea hit me, the one that hits a lot of people nowadays: *let's vibe code an app around it*. That's what gave me the motivation to build **PACTO**. Here are some screenshots of my bouts.

<figure class="fig fig--pair">
  <div class="fig__frame">
    <img src="/figures/productivity/pacto-log-1.png" alt="PACTO's log screen in green on black: a table of bouts with outcome, minutes, start and end time. A tick marks a delivered bout and a cross an undelivered one." width="382" height="367" loading="lazy" />
    <img src="/figures/productivity/pacto-log-2.png" alt="PACTO's log screen for Monday, August 3, showing 1.7 hours worked across four ticked bouts of 10 to 30 minutes each." width="382" height="366" loading="lazy" />
  </div>
  <figcaption>PACTO's log. Every bout is a promised outcome, its length and when it ran: ✓ if it was delivered, ✗ if not.</figcaption>
</figure>

## How PACTO works

Whenever I start a bout, it asks me what exactly I'm going to produce in that bout and how long the bout is going to be. Once I put that in, the app basically disappears; it minimizes. It chimes once I'm done, asking me if the outcome was delivered. If yes, do I want to move to the next bout? If no, do I want to shift it into the next bout, or just discard it?

And since every bout is logged, I can look back and see how long I typically need for a particular type of problem, which is also a good metric to know. That goes towards exam preparation: you know what kind of problem takes you how much time, so you can plan properly and attack the ones that typically take more time than they should, and prepare according to your strengths.

I think this is one of the best productivity tools I have used, and I'm happy that I built it through my own reasoning and research.

## Isn't this just Pomodoro?

One could say that this is just an extension of the Pomodoro technique. And I agree, to a large extent it is Pomodoro. But the power of this system is not just in the bouts, it's that it **concretely tells you what done looks like**. The ledger part, is the actual spine of the system, in my opinion. It has helped me see what a productive day looks like and how much I perform over the weeks when I use this system.

## Is this system perfect?

No, it's not. It assumes that you will achieve the outcome in the given bout, which sometimes isn't the case. And because the app is really minimalistic, it only chimes once. You can also ignore it and just keep working, so the overall time spent might not be logged perfectly. But it gets the job done.

If you want to try it, please take a look at [this repo](https://github.com/Tushar-R-Tyagi/Pacto) and I would love to hear if this system helps you :)
