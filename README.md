# Composition

A training log that looks and feels like an old spiral notebook.

This is a plain web app: HTML, CSS and JavaScript, with nothing to install and
no build step. Put the folder on any web host and it runs.

## Where things live

| Folder | What is in it | Safe to edit by hand? |
| --- | --- | --- |
| `content/` | Colors, wording, the lift list, the cardio list, the muscle map's words, the tape measure's places and the daily verses | Yes. See `HOW-TO-EDIT.md` |
| `art/` | The gym, drawings, paper texture | Yes, swap a picture for one with the same name |
| `styles/` | How things look: layout, type, the page flip | With care |
| `app/` | How things work: pages, saving, sound | With care |
| `index.html` | The frame: cover strip, rings, tabs | With care |

## How the app fits together

- `app/main.js` starts everything and hands each page what it needs.
- `app/router.js` turns pages. The address ends in a page name such as
  `#cover` or `#today`; the cover has no tab, and the "Composition" name at
  the top opens it; the list of pages is `ROUTES` at the top of the file.
  The five tabs are kept, already drawn, in a pile under the open page, so a
  turn starts at once and each tab is where you left it; they are written out
  again in a quiet moment once something they show has changed.
- `app/dividers.js` is the row of paper dividers inside Notebook, Stats and More; it
  remembers which one was open. The look is in `styles/tabs.css`.
- `styles/notebook.css` puts the notebook itself together: the pad, the steel wire,
  the raised letters and the tab card, from pictures named `pad-*.webp`.
- `app/flip.js` builds the bending sheet for the page flip; the timing is in
  `styles/motion.css`.
- `app/pages/` has one file per page. Each exports `render(el, ctx)` and
  draws itself into `el`.
- `app/log.js` is the arithmetic behind a workout page: last time's numbers,
  estimated maxes, plates, warm-ups, records, filing. It never touches the screen.
- `app/gym.js` lists everything in the garage that can be earned, what it counts and what it takes. `app/pages/gym.js` is its page under More, and `app/gymplaces.js` where each picture stands.
- `app/strength.js` is the Stats arithmetic: weigh-ins, best lifts, Wilks,
  DOTS and strength levels. `app/measures.js` is the tape measure
  (measurements kept in inches, shown in centimeters with kilograms).
  `app/photos.js` keeps progress photos in the phone's own picture store
  (IndexedDB), shrunk to 1400 px; they are not part of backups. `app/chart.js` draws the hand-plotted charts.
- `app/rest.js` is the rest timer above the tabs.
- `app/export.js` makes the spreadsheet download (CSV of every set, cardio
  entry, weigh-in and measurement) and hands files to the device.
- `app/muscles.js` is the muscle map's lookups: which parts a lift trains
  and which lifts train a part. `app/musclepick.js` is the "Muscles it works"
  chooser for lifts you write in yourself.
- `app/garage.js` is Papa's garage: one picture behind everything, with him standing in it. It never moves. `app/lower.js` is what moves: the notebook, down when Map is tapped and up for any other tab, or by a finger on the rings. How quick, how bouncy and how far it leans back are named at the top of that file. Its look is at the top of `styles/map.css` and in `styles/notebook.css`.
- `app/pages/map.js` is the Map tab: the figure, his card, the buttons, turning around. `app/pages/list.js` is the list of every muscle.
  `app/mapart.js` builds each view once from fast layers (made from a 3D
  model by `tools/art/3d/`): the tap shapes, the light side (garage only),
  the shading and pencil lines as pictures colored by the look, and the sheen; it colors a
  picked muscle and makes a card's close-up; `app/musclecard.js` builds a muscle's trading card (front:
  what it does and a "Did you know?"; back: sets this week, last trained and
  the lifts that train it). "This week" shades each muscle by its sets this
  week in four steps (`heatStep` in `app/muscles.js`, colors `--heat-1` to
  `--heat-4` in `content/colors.css`). The look is in `styles/map.css`.
- `app/pages/meet.js` is Meet day: three attempts for each of the Big Three
  from your maxes (`PLANS` holds the shares for each plan), with plates and
  warm-ups to the opener, and a countdown to the meet's date.
- `app/units.js` turns pounds into kilograms and back; everything is worked
  out in pounds.
- `app/store.js` saves to the device and makes backups.
- `app/figure/`: the live 3D figure on the Map tab (`map3d.js` runs it; `poses.js` holds the 15 poses and the Flex it moves as joint angles; three.js is kept here too). He is made of clay. He loads once the app is open and nobody has touched it for a moment; until then a still picture (`art/him-*.webp`) stands on the same spot. The model is `model/figure.bin` (3 MB) and `model/figure.json`, made by `tools/art/clay/`. Phones without WebGL2 get the flat drawing on paper instead. The offline copy keeps the model once saved (see `KEEP` in `sw.js`); a new model needs a new `CACHE` name.
- `app/figure/gym3d.js` draws the gym as real 3D around him (`model/gym/`, made by `tools/art/clay/export.py`; the light is baked into its pictures), and `app/figure/lifts.js` has him do the squat, bench press and deadlift in it, from the Pose strip. Until the gym is in, and in the one-file preview, the room pictures stand in for it.
- `app/feel.js` and `styles/feel.css`: how things move under the thumb (springs, sliding switch highlights, the tab highlighter, buttons that fill and check, find boxes that open). The spring is `--spring` in `styles/motion.css`; `--spring-time` makes everything softer or snappier.
- `app/sound.js` builds every sound from scratch; there are no sound files.
- `app/ui.js` has small helpers the pages share.

To add a page: add a file in `app/pages/`, list it in `PAGES` in
`app/main.js`, and add it to `ROUTES` in `app/router.js`.

## What gets saved

One object, kept in the browser on the device (see `app/store.js`):

- `settings`: sound, units, default rest length
- `draft`: the page being written today, or nothing
- `pages`: every filed page, oldest first
- `customLifts`: lifts the person added themselves, with the muscles they work
- `gym`: what has been earned for the garage and when (`earned`), and what is put away (`away`)
- `earned`, `stickers`, `stickersSince`: left over from when there were stickers; kept, not used
- `weighins`: bodyweight in pounds by day
- `maxes`: one-rep maxes logged straight in, with their unit and day
- `liftNotes`: a standing note for each lift
- `measures`: tape measurements in inches, by place and day
- `meet`: the meet being counted down to, its date and name, or nothing

## The live app

GitHub hosts the app for free from the `main` branch. Once hosting is on
(repository Settings, then Pages, then "Deploy from a branch", `main`, `/`),
it lives at https://vinceman3.github.io/Composition/ and updates a minute or
two after each merge. On a phone, open it and choose "Add to Home Screen".

It works offline: `sw.js` keeps a copy of the app on the phone and refreshes
it in the background, so a new version shows on the launch after it is
merged. Every file in `art/` must be listed in `ART` at the top of `sw.js`
(a test checks this).

## Running it on your own computer

Browsers will not load the app by double-clicking `index.html`; it needs a
small local server. With Python installed, open a terminal in this folder and
run:

    python3 -m http.server 8000

Then visit http://localhost:8000 in a browser.

## Checks

`tools/` holds the browser checks, the preview builder and the scripts that
drew the art. See `tools/README.md`.

## Build steps so far

1. Foundation: the notebook frame, five tabs, page flips, sounds, saving, backup. (done)
2. Logging: today's page, add a lift, cardio, rest timer, filing a page, the daily verse,
   movable stickers and the first earned stickers. (done)
3. Looking back: open and fix filed pages, the lift library, one lift's history,
   lift notes, this week, the boxing round timer. (done)
4. Art: a pen sketch pose for every muscle group, for the corners of the pages.
5. Stats: the Big Three with strength levels, total, Wilks and DOTS, a score
   calculator, charts, weigh-ins, the training calendar, records. (done)
6. Polish: lb and kg, the dim garage look, logging maxes directly, the Big Three
   redesign, a home-screen icon, working offline. (done)
7. New sections: muscle map first (This week shading done), then programs, food log,
   lessons, meet day (attempt planner and countdown done).
8. Launch: accounts and sync, privacy page, app stores.

## Ideas for later

- A learn section: anatomy and physiology trivia and quizzes.
- Games for rest breaks, like a retro boxing game.
- Trainer mode: one notebook per client, with plans for each.
- A news page: app updates and new features, plus news, events and
  discoveries from bodybuilding and powerlifting.
