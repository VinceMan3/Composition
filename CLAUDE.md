# Working on Composition

Composition is Vince's training log, styled after his Papa Al's baby-blue
spiral composition notebook. It is headed for a public launch, mobile first:
"a notebook you keep", unique, personal and professional.

**Start every session by reading `notes/handoff.md`** (where things stand),
then `notes/roadmap.md` (the plan). `README.md` explains how the app fits
together and `tools/README.md` the checks.

## How Vince wants to work

- Ask before assuming. He wants real questions on anything that is his call
  (look, wording, what counts as earned), a few at a time, numbered.
- Plan before building on anything big. Get the plan approved first.
- No em dashes anywhere: app wording, docs, commit messages, replies. Use
  commas, colons or semicolons.
- Professional but not stiff, in replies too.
- Plain, friendly wording in the app and in code comments. He edits
  `content/` by hand, so keep it readable for a non-programmer.
- Stickers and awards should be hard to earn.
- Claude merges its own pull requests; no approval needed (Vince, Dec 18).

## Getting the most out of each round (Vince, Dec 18)

Do these without being asked:

- **Explore, then build.** For anything about the look or feel, start in
  explore mode: several quick, throwaway versions (stills or a scratch page),
  no pull request and no full checks, so Vince can pick. Only the winner gets
  built properly in build mode with the full workflow below. Say which mode a
  round is in.
- **Ask for pictures.** Before visual work, ask for 3 to 6 reference images
  and what he likes in each, if he hasn't sent any. Offer a few named styles
  to react to when he has none.
- **Checkpoints with stills.** On long work, send screenshots or stills at
  each milestone so he can steer early, rather than one reveal at the end.
- **Keep going on long runs.** When he sets a bar and steps away, work toward
  it without stopping for small decisions; take the safer choice, note it, and
  list those choices when he's back.
- **Name the priority.** When a round has several items, say which one goes
  first and why.
- **Fresh session per phase.** When a session gets long or a new phase starts,
  update `notes/handoff.md` and suggest a new session with a short starter
  prompt he can paste.
- **Be honest about the work.** Say plainly what looks weak, including your
  own work, and suggest the better path even when he didn't ask.

## Rules of the codebase

- Plain HTML, CSS and ES modules. No framework, no build step for the app.
- Every word the app shows lives in `content/wording.js`.
- Every color is a token in `content/colors.css`. The light look is the opposite
  of the dark one in every way: near white pages, light blue cover, deep blue
  buttons and trunks, gold, a little burnt orange, a bright white gym. (The
  token names are older than the look: `--maroon` is deep blue there.) The dim garage look is the
  `:root[data-look="garage"]` block there: gunmetal paper, maroon cover,
  maroon in place of baby blue, dark greys and black, hints of deep purple.
  New colors need a garage value too, and must stay readable on both papers.
- Everything is worked out in pounds; `app/units.js` converts for display.
  Past pages stay in the unit they were written in.
- The live site is in a folder (`/Composition/`), not at the top of its address.
  Never set a picture from script with a color token (`var(--room)` and the like):
  the address in it only works from a stylesheet. Use a class. The checks serve the
  app from such a folder too.
- Any new file in `art/` must be added to `ART` in `sw.js` (a check enforces it).
- Design for a 390 px wide phone first.
- How the gym and he should look (materials, shine, light, color, camera): `notes/visual-style.md`.
- How the videos should feel (pace, animation, sound, cards): `notes/video-style.md`. Read it before writing or filming a short.
- Satisfying sound and motion matter: sounds are built in `app/sound.js`,
  inner pages turn fast (180 ms), the cover curls (300 ms). New moves stay
  silent unless he asks.

## Workflow for each round (build mode)

1. Branch from `main`, build, then run the checks (all must pass) on the app
   and on the preview build. Add checks for anything new.
2. Let Vince try it on his phone. In a claude.ai chat: rebuild the preview
   (`python3 tools/build-preview.py`) and update the existing Claude preview
   page. In Claude Code on his computer: serve it on the Wi-Fi (see
   `notes/handoff.md`), or use GitHub Pages once it is on.
3. Push, open a pull request and merge it.
4. Update `notes/handoff.md` at the end of every round.
5. GitHub Pages serves `main` at https://vinceman3.github.io/Composition/
   once he turns it on in Settings.
