# Programs: draft plan

Status: dropped for now (Vince, Dec 17: "I don't think they are needed because people will follow their own"). Kept here in case it comes back. Before that, on Dec 16, he had approved all the templates below and asked that users can always add their own programs.

Vince chose "programs via free logging, classic templates, and a custom program builder" when the app was first planned; free logging is what the app does now.

## What a program is
- A program is a list of training days that repeat in a cycle (for example 4 days a week, or A and B alternating), each day a list of lifts with sets, reps and a weight rule.
- Weight rules, so the notebook can fill the numbers in:
  1. A share of a training max (5/3/1 style: 65, 75, 85 percent and a "plus" set).
  2. Last time plus a step when every rep was made (linear progression: +5 lb on squat and deadlift, +2.5 or +5 on presses).
  3. Your choice (bodybuilding splits: the app pencils in last time's numbers like it does now).
- Following a program changes only how today's page starts: "Start Day 2 of 5/3/1" fills in the lifts, sets and weights, ghosted in pencil like "last time" is now. Everything after that is the page you know: check sets off, change numbers, add a lift, file it.
- The program keeps its place: which day is next, and its training maxes, which go up at the end of each cycle (5/3/1) or after each made session (linear).

## Templates (approved Dec 16: all of these)
- 5/3/1 (Wendler), 4 days: squat, bench, deadlift, overhead press, with simple assistance.
- A beginner 3 x 5, A and B days alternating (squat every day, bench and press alternating, deadlift and rows alternating).
- Texas Method: volume, recovery and intensity days.
- Push, pull, legs (6 days, or 3).
- Arnold split: chest and back, shoulders and arms, legs (golden era, fits the app's look).
- Something Papa ran, if Vince can describe it (would make a great story for the app).

## The custom program builder (required: users must be able to add their own)
- Name it, set the days, add lifts to each day from the lift list (same chooser as adding a lift), with sets, reps and a weight rule. Edit any time. A template can also be copied and changed.

## Where it lives
- A "Programs" section in Notebook (next to the lift library), with each program's card: its days, its next day, its training maxes.
- On Today, before a page is started: "Start [program] Day N" above "Repeat a page".
- Templates live in `content/programs.js` so Vince can edit them by hand, like lifts and verses.

## Still to ask Vince if it comes back
1. Should a program be able to deload or reset a lift on its own after missed reps (the classic rule: three misses, drop 10 percent), or just show a note and let him decide?
2. Training maxes for 5/3/1: from his best (90 percent of an estimated max is the classic start), or typed in?
3. One program at a time, or several (for example a strength program plus a separate arm day)?
