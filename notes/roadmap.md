# Composition: roadmap (Dec 18, 2026; phases 4 to 7 added Dec 21)

A first draft for Vince to push on. His Dec 18 answers are at the bottom; phase 2 starts with a style sheet of stills for his approval.

## What it is for
**A notebook you keep** (Vince, Dec 18). In his words, it should be "unique, personal, and professional in a way that others aren't": detailed anatomy, a quality art style that is easy to understand and follow, dramatic lighting, and everything feeling like you can touch it, real and reacting.

A training log that feels like a keepsake: Papa Al's notebook, made for your own lifting. Private and offline, no account, no ads. For lifters who train on their own and want a record that is theirs, powerlifters and bodybuilders alike.

## What already sets it apart
- **Identity.** Most loggers look like spreadsheets or fitness dashboards. This one looks like something you would keep on a shelf, with a story behind it.
- **Private by default.** Everything stays on the phone; backups are a file you own.
- **Both cultures in one place.** Meet tools (attempts, plates, warm-ups, Wilks and DOTS) next to bodybuilding ones (poses, tape, photos, the muscle map).
- **Your training on a body.** The 3D figure shades by what you did this week.
- **Earned, not handed out.** The things in the gym are hard to get.

## Honest weak spots
- **Coherence.** Features arrived one round at a time, so pages differ in spacing, type sizes, card styles and button shapes. This is most of what reads as "not professional yet".
- **The figure's art direction.** Uneven lighting (white torso, dark legs), floating in space, purple lines in the garage look reading as neon and see-through.
- **First run.** Done Dec 21: a taped note on Today says how a page works, and the empty pages point to page one.
- **Weight.** Done Dec 19: the model is 3.3 MB (it was 20).
- **Nothing ties a week or a year together** into a story you would want to look back on or show someone.

## Phases
### 1. Foundation and polish
- Design system pass: one type scale, one spacing scale, one card style, one button family, one icon set; tokens in `content/colors.css` and a new sizes file.
- Page by page audit at 390 px in both looks, with before and after shots for Vince (the UI Design Review plugin's review and polish skills help here).
- First run: done Dec 21.
- Model weight: done, 3.3 MB.
- Accessibility: VoiceOver labels, contrast in both looks, reduced motion.

### 2. Figure art direction
- Approve a style sheet of stills first, then build.
- Comic with the 3D feel of clay, dramatic lighting, a fixed key light so torso and legs read the same.
- Ground it in Papa's garage gym.
- A bit of warm skin tint so it comes off the page.
- Garage look lines in a dark natural red instead of purple.
- Card close-ups drawn from the model: done Dec 19.

### 3. Make it special (pick from the ideas)
- **Year in review:** a notebook spread at year's end with totals, best lifts and the figure shaded by the whole year.
- **Print the notebook:** a year of pages as a PDF laid out like the real book, ready to print and keep.
- **Share a page:** send a workout as an image of the notebook page; no account needed.
- **Meet history:** save meet day results, attempts made and missed, and a platform mode for the day itself.
- **Posing practice:** a routine timer that walks through the poses on the figure, for show prep.
- **Learn:** anatomy quizzes from the muscle cards.
- **Later, with an app wrapper:** Apple Health and Health Connect for weigh-ins, a watch app.

### 4. The gym you build (started Dec 21)
- 23 things to earn in five areas, chrome then gold: `notes/gym-unlocks.md`.
- One connected gym with five areas, not five rooms: `notes/connected-gym.md`.
- See what the chrome and the gold look like before earning them.
- Move things between set spots in each area.

### 5. The floor plan (Vince, Dec 21)
- A top-down map of the whole gym, drawn like a plan in the notebook.
- Move things anywhere on it, not only between set spots, and the gym is drawn from it.
- Room to add more areas later (five for now).

### 6. He does every exercise (Vince, Dec 21)
- The figure performs each of the 97 lifts, with good form, in the gym.
- Short teaching clips in the app, on each lift's page.
- The same clips made to post online, with the notebook's look.
- Needs: a rig that moves well, a motion per lift (keyed by hand or from reference), and a way to
  render clips. A big job; worth a plan of its own with a few test lifts first.

### 7. Anatomy to learn from (Vince, Dec 21)
- A second figure with bones and organs under the muscles, to teach anatomy.
- Peel back layers: skin, muscle, bone, organs. Tap a part for its card.
- Z-Anatomy (CC BY-SA) has the bones and organs already; its license needs credit and share-alike.

### 8. Launch
- Settle the art rights: the friend's back double biceps sketch, Z-Anatomy attribution (CC BY-SA).
- Privacy page and terms, a support email, a simple landing page.
- Web app first for friends to beta test (GitHub Pages), App Store later.
- Name and icon check.

## Vince's answers (Dec 18)
1. The point: "a notebook you keep".
2. Figure style: comic, but with the 3D feel of clay. Dramatic lighting; it should feel touchable and react.
3. Grounding: the garage gym.
4. Color: a bit of warm skin tint; try dark natural red lines in the dim garage look.
5. Launch: web app first for friends to beta test; App Store later.

Settled later on Dec 18: the look is the "Bulb light" still, with the same room lights-down for the dim garage look. Details are in `notes/handoff.md`.
