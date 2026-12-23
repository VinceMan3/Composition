# Exercise shorts: the plan (Dec 22, 2026; revised that evening)

Approved by Vince on Dec 22. Milestone 1 is built but reopened: see "Milestone 1" below. Read
`notes/handoff.md` and `notes/3d-gym-brief.md` first; this picks up from the master scene described there.

**The goal, in Vince's words:** "I give a prompt (and sometimes a study), and you generate an
accurate 30 to 60 second vertical short: validated exercise motion, correct anatomy, a
text-to-speech voice, captions." A study is cited on screen with its possible faults. Not every
video is about a study. Nothing is recorded per exercise: the motion is worked out from a
written definition of the exercise and of the body doing it.

**The order:** squat, bench press and deadlift built and fully checked first; then curl,
overhead press, row, pull-up and lunge. Accuracy before looks.

**Approved by Vince, Dec 22.** His answers to the questions:
1. OpenCap: use Pose2Sim on the laptop.
2. The default body: the current figure (1.73 m).
3. Bodies: the 5th to 95th percentile of adult men (ANSUR II); women's proportions later.
4. Squat depth: hip crease 3 cm below the top of the knee, a 0.3 to 0.6 s pause.
5. Voice: male, American, upbeat.
6. Captions: a line at a time.
7. Scripts: Claude drafts, Vince approves before rendering.
8. Where: YouTube Shorts, TikTok and Reels (so every safe area must hold for all three);
   probably not in the app.
9. Downloads: OK to install OpenSim, Pose2Sim, Kokoro and espeak-ng.

**Changed by Vince later on Dec 22,** after trying the lifts:
1. **No recording session for now.** He would rather use good online videos of the lifts, from
   several angles (confirmed). What they may be used for is in section 3; filming (section 9) is
   the fallback.
2. **Metal:** matte, old-school cast iron, worn steel and dull black paint, for the plates, bars
   and racks. Chrome and gold stay as rewards but much less reflective.
3. **Walls:** no shiny patches on single tiles; the dim look's walls light enough to see.
4. **Trunks:** they must move with him like tight clothing, and always cover him.
5. **Squat muscles:** the adductors are helpers (orange), not main (red).

### Milestone 1: where it stands (Dec 22, evening): reopened
**Still to fix before milestone 2** (found in a review of the merged version, PR 60):
- **Squat legs roll over (bug).** From about 2.0 to 3.1 s both legs turn 180 degrees: calves in
  front, hamstrings on top. `legsTo()` in `app/figure/lifts.js` takes the way the toes point as the
  front of the thigh, which fails once he passes parallel. Use the direction square to the thigh,
  in the plane the knee bends in. Tried in a scratch copy: it works.
- **Squat depth is not met.** The 3.1 cm below was measured on the rolled leg. With the legs
  right he is about 0.6 cm above parallel, so the hips must go lower, then bar and balance again.
- **Trunks crop through (bug)** in every lift; on the bench press they leave the pelvis uncovered.
  They are a separate shell with its own smoothed bone weights (`tools/art/clay/live.py`), so skin
  and cloth move apart. Likely fix, not tried yet: make them from the skin's own surface, with the
  same weights and squeeze. The small gaps in the skin at the hips close at the same time.
- **Shiny metal and tiles.** The export bakes reflections into the gym's pictures, so they stay
  frozen on the plates and probably on the wall tiles too. Leave glossy light out of the bake; a
  soft highlight is drawn live.
- **Dim walls too dark:** half of each dim wall picture is darker than about 10 to 14 out of 255.
- **Squat adductors to helpers** (Vince): **done.** The lift (`app/figure/lifts.js`), the definition
  (`motion/exercises/squat.toml`) and the lift list (`content/lifts.js`) all say the same, and a
  check keeps the three in step for every lift.
- **New checks:** kneecaps and shins face the way the toes do, in every lift at every moment; no
  skin through the trunks and no holes, in every lift and pose.

The two bugs come first. The look goes to Vince as stills, then one export of the gym.

Done and merged (PR 60):
- **Bench grip:** the bar in the palm, every finger and the thumb closed round it
  (`app/figure/grip.js`). Measured on the skin every tenth of a second: the palm touches the bar
  (about 1 mm of squash), no finger more than 3 mm into it. One honest limit: the bar sits across
  the top of the palm, not on the heel of the hand where coaches put it for the bench; on this
  figure the heel puts the bar 1 cm into the thumb muscle. A softer hand model in milestone 3
  could fix that.
- **Squat:** one smooth move down and one up (minimum jerk timing; it stops only in the holds),
  a 0.4 s pause. (Its depth and its legs at the bottom are wrong: see above.)
  The bar rests on the traps, 2.6 mm into the skin at most.
- **Deadlift:** the bar over the middle of the foot; his hips rise until the shins just touch it
  (1.7 mm at the start, never crossing); a real lockout (standing tall, shoulders behind the bar).
- **Plates:** the build scripts now mark each object itself instead of trusting its name; the gym
  is exported again. A check makes sure no unfiled geometry sits inside a bar.
- **Muscles:** bench, chest and triceps main, front delts helping (Stastny 2017); deadlift,
  lower back, quads and glutes main, hamstrings helping (Martín-Fuentes 2020). Also in the
  lift list (`content/lifts.js`), so the This week shading agrees.
- **Definitions:** `motion/exercises/*.toml`, `motion/bodies/`, `motion/evidence/sources.toml`.
- **Checks** (all in `tools/test/run.py`): palm on the bar, fingers round it, nothing through
  him, shins touched not crossed, squat depth, no stops except holds (it catches both of the old
  squat stops), every plate on its bar (it catches today's two lost plates).
- **Installed:** OpenSim 4.6 (newer than the 4.5 planned) and Pose2Sim 0.10, in their own conda
  environment `opensim` (`%USERPROFILE%\anaconda3\envs\opensim`).

License findings while installing:
- Pose2Sim's code is BSD 3-Clause. Its two OpenSim models carry no license of their own: one is
  "adapted from Rajagopal et al." (SimTK, MIT use agreement), the other from Beaucage-Gauvreau et
  al.'s lifting model with a detailed lower back (terms on its SimTK page to read before
  monetizing).
- The pose weights Pose2Sim downloads on first use (RTMPose, from OpenMMLab) were trained on
  research datasets, several of them for non-commercial use only. We never publish the weights or
  the detections, only joint angles we check against the papers, but **before monetizing, confirm
  this or switch to a pose model with clean data terms**. Nothing has been downloaded yet.

Still to do in milestone 1: the fixes above, then you check the lifts on your phone and read the
three definitions.

---

## 1. The three bugs, and why they happen

I ran the app in a browser and read `app/figure/lifts.js` to find the cause of each. All three
are fixed in milestone 1. They also show that **the checks we have measured the wrong things**:
the hand check measures the wrist bone against where the wrist was told to go, so it passes
while the bar goes through the hand.

**It happened again (evening of Dec 22):** the new depth check passed on a leg that was turned
backward. So every check that measures a spot on him must also know it is the right spot, and
nobody calls a lift done from numbers alone: stills from the front, side, back and three quarters,
at the hardest moment, are looked at too.

| Bug | Cause | Fix |
|---|---|---|
| **Bench: the bar passes through the back of his hand** | The hand is placed by its wrist, 7 cm back from the bar along the line of the forearm. Nothing says the bar sits in the palm: the hand bone is left straight and the fingers curl to a fixed fist that does not know where the bar is. | The bar is held at a **grip point** fixed in the hand (on the palm side, at the base of the fingers, a bar's radius off the skin). The hand is turned so the palm faces the bar, then each finger curls until it touches the bar (a 29 mm shaft), thumb round the other way. |
| **Squat: a stop near 45 degrees, going down and up** | Between any two key positions the code slows to a stop (`at()` eases each piece on its own). The squat has a middle key position each way, so he stops there. Also only 0.2 s at the bottom and hips at 0.47 m. | One smooth curve through all the key positions (minimum jerk timing, the shape human movements follow), so he only stops where the definition says *pause*. Deeper: hip crease below the top of the knee, measured on him, not a hip height. A short pause at the bottom. |
| **Deadlift: the bar goes through his shins and ends up behind him** | Nothing keeps the bar out of his body. The knees are pushed forward by the leg reach with no idea where the bar is, and the lockout puts the bar 8.5 cm forward of mid foot, which on him is inside the thighs. The start is also low (hips 8 cm above the knees). | The bar is placed first, over mid foot, and the body must keep a skin's width clear of it: shins touch, never cross. Start hip height from the literature (below). |
| **Deadlift: some left plates stay on the floor** | Two of the inner left plates were never filed under the bar. In the exported gym they belong to `shell` (the building), at x -5.37 to -5.28, so they never move. Most likely cause: `scene.py` and `gym.py` keep track of what belongs to what **by object name**; when the one-room scene is cleared for the connected gym, names are freed and reused, and the reused ones are skipped. | Track pieces by the object itself, not its name; export again; and a check that every plate of every bar moves with its bar. |

---

## 2. How it fits together

Five layers, each one a file the next one reads. The motion knows nothing about cameras,
colors or words, so the same motion can be shown any way.

```
exercise definition  +  body definition           (you can read and edit these)
        |
        v
OpenSim: scale the skeleton to the body, solve the motion          (the source of truth)
        |
        v
motion file: every bone, the bar, contacts, phases, per frame      (renderer independent)
        |
        +--> checks (every exercise, every body, every technique)
        |
        +--> the figure's rig (app, three.js)   +--> Blender (Eevee drafts, Cycles finals)
                                                          |
script: words, study, cameras, highlights  ---------------+--> the short (voice, captions, cards)
```

### Where it lives
A new `motion/` folder in the repository for the laptop pipeline (Python), apart from the app.
The app keeps working exactly as now until milestone 3 swaps its moves for the solved ones.

```
motion/
  exercises/squat.toml, bench.toml, deadlift.toml    what the lift is, in plain words and numbers
  bodies/default.toml, tall.toml, short-arms.toml... who is doing it
  evidence/muscles.toml                              which muscles, by phase, with the papers
  evidence/sources.toml                              every paper and page used, with DOI
  solve.py      definition + body -> OpenSim -> motion file
  retarget.py   motion file -> the figure's bones (app and Blender)
  check.py      every check, over the whole range of bodies and techniques
  report.py     a page of pictures, graphs and pass or fail
motion/scripts/<name>.toml                           one short: words, study, cameras
```

TOML is used for the definitions because it reads like a form, allows notes after a `#`,
and Python reads it with nothing to install.

### The exercise definition (example, shortened)

```toml
name = "High-bar back squat"
equipment = "barbell in the rack, 20 kg bar, 29 mm shaft"

[bar]
rests_on = "upper traps"           # high bar: on the traps, above the shoulder blades
over = "mid foot"                  # seen from the side, the bar stays over mid foot
drift = 0.03                       # meters it may wander forward or back

[grip]
width = "1.2 x shoulders"          # hands a little wider than the shoulders
hold = "full grip, thumbs round"

[feet]
heels_apart = "1.0 x shoulders"
toes_out = [15, 30]                # degrees, allowed range
flat = true                        # heels and toes stay down the whole rep

[depth]
rule = "hip crease below top of knee"
by = 0.03                          # meters below

[phases]                           # seconds; "pause" is the only place he stops
brace   = { time = 0.6, hold = true }
down    = { time = [1.6, 2.2] }
pause   = { time = [0.3, 0.6], hold = true }
up      = { time = [1.0, 1.5] }
lockout = { time = 0.5, hold = true }

[limits]                           # what must never happen
knees_track = "over the toes"      # knees go out in line with the feet
back = "flat: lumbar flexion change under 15 degrees"
balance = "center of mass of him and the bar over mid foot"

[sources]
depth = ["glassbrook2017", "hartmann2013"]
bar_path = ["glassbrook2017"]
```

Every number carries its source, or says plainly it is a hand-set choice.

### The body definition
Height, weight, and each segment's length as a share of height (thigh, shin, foot, trunk,
upper arm, forearm, hand), plus mobility: how far the ankle bends forward with the knee bent,
how far the hip bends, shoulder reach. The default body is the current figure (1.73 m). The
range of bodies comes from a public anthropometric survey (ANSUR II, US Army, public domain):
the 5th to the 95th percentile of each length, and the awkward mixes (long thighs with a short
trunk, long arms, stiff ankles) that change how a lift looks.

### The motion file
One file per exercise, body and technique: per frame, the position and turn of every bone,
the bar's position and turn, which contacts hold (feet, hands, back on the bench), the phase,
the center of mass, and a record of which definition and body made it. Also saved as an
OpenSim `.mot` so OpenSim can open it again. Cameras, colors, words: none of that is in it.

---

## 3. The libraries, and what each one is for

| Job | Choice | License | Notes |
|---|---|---|---|
| Biomechanics, source of truth | **OpenSim 4.6** (installed; Python, through the Anaconda already on the laptop) | Apache 2.0 | Scaling, inverse kinematics, joint limits, and Moco for motions that obey physics. Windows builds exist for Python 3.11. |
| Musculoskeletal model | **Pose2Sim's lifting model** (flexible spine, made for lifting) or **LaiUhlrich2022** (OpenCap's, built for deep knee and hip bending) | Pose2Sim BSD; the model files' own terms to be read in milestone 1 | Rajagopal 2016 (the parent of both) is under SimTK's "MIT Use Agreement". The deep-flexion paper's page shows no license, so I read the file headers before using it. |
| Turning videos into motion (only our own, or ones we have the rights to) | **Pose2Sim**, installed on the laptop | BSD 3-Clause | On hold unless we film or license footage. Any two or more phones; checkerboard calibration; scaling and IK in OpenSim built in. Use its body-only pose model: its whole-body model is marked non-commercial. |
| Pose detection inside Pose2Sim | RTMPose through rtmlib | Code Apache 2.0; **weights depend on their training data** | To check in milestone 1 which weights are free for commercial use. |
| Rig, render, video assembly | **Blender (bpy 5.0.1, already installed)** | GPL (the outputs are ours) | Eevee for drafts, Cycles for finals, its video editor for captions and cards, its own ffmpeg for the file. Nothing else to install. |
| Collision checks on the real skin | Blender's BVH tree (in bpy) | GPL | Bar against skin, body against bench, finger against bar, per frame. |
| Voice | **Kokoro-82M**, on the laptop, no account | Apache 2.0 (weights); MIT (code); uses espeak-ng (GPL) as a tool | See section 6. |
| Captions timing | The voice's own word times; if not good enough, **faster-whisper** to line words up with the audio | MIT | |
| Muscle model estimates (optional, later) | OpenSim static optimization or Moco | Apache 2.0 | Always labeled "model estimate". |

### The reference tools you asked about

**OpenCap** (Stanford): two iPhones, an app, processing in their cloud, OpenSim motion back.
Very good at this job. **But its terms forbid it here:** the service is free "for academic or
non-profit organization non-commercial research or educational use only", "Use of the Service by
any commercial entity for any purpose... is prohibited", and you agree "not to use the Service for
commercial advantage, or in the course of for-profit activities". All data, videos included, is
visible to their team and may be used for their work. Composition is headed for a public
launch, so even unpaid videos that promote it could count as for-profit activity. Their code
(`opencap-core`) is Apache 2.0, but it expects videos recorded through their app. **My
recommendation: Pose2Sim on the laptop**, which does the same job (several phones,
calibration, OpenSim scaling and IK) under a BSD license, with your videos never leaving the
laptop. OpenCap stays an option if you write to them and they agree (question 1).

**MediaPipe Pose** (Google, Apache 2.0): 33 points from one camera, fast, runs on a phone.
Good for: rough 2D checks, a quick look at timing and bar path from the side. Cannot: give true
depth (its model card says depth is relative to the hips and only up to scale), see a hidden
limb well, or give joint angles you could trust for the checks. Use: a quick second opinion
on a side view, never the source of truth.

**DeepLabCut** (LGPL code): you label your own points on frames and it learns them; 3D from
several calibrated cameras (with Anipose, BSD). Good for: tracking things no other tool
tracks, such as **the ends of the bar** or a plate, which would make the bar path exact.
Cannot: track a person without you labeling hundreds of frames first; its ready-made
SuperAnimal models are for animals and are research only. Use: maybe later, only to track the
bar, if the bar from the wrists is not exact enough.

**OpenSim** itself is the judge: the motion is only accepted once it is a real skeleton,
within joint limits, in balance, touching what it should.

### Online videos of the lifts (Vince's choice, Dec 22)
**The motion comes from the written definition and OpenSim, so no video is needed to make it.**
Videos are there to judge it against.

- **To look at:** any public video, watched on its own site. Pick two or three good ones per lift
  (front, side, three quarters or behind), from federations or known coaches, and write down the
  link, the angle and what it shows in `motion/evidence/videos.toml`. We compare by eye, and note
  timing and positions in our own words. They need not be the same lifter or the same rep.
- **Not without permission:** downloading a clip, tracing motion from it, or showing it in a short.
  That needs the owner's written permission or a license that allows commercial use.
- **To measure from several angles at once,** the cameras must film the same rep, in step, and be
  calibrated. Ordinary online videos are not, so they cannot replace a recording in Pose2Sim.
- **Looked for on Dec 22:** no free set was found that has all three lifts from several angles and
  allows commercial use. The closest is **Fit3D** (four cameras plus motion capture, with a barbell
  group; bench press not confirmed). It is for non-commercial use only; a commercial license has to
  be asked for (licenses@imar.ro). Do not download it for this unless they agree.

If the papers and the eye are not enough for a lift, the choices are: ask Fit3D, license footage,
or film it (section 9).

### Coaching sites (terms read Dec 22)
- **MuscleWiki** (terms read on its site): all content is "the sole property of MuscleWiki"; no
  copying "without prior written permission". Some videos and text "may be shared with
  MuscleWiki branding", "only for non-profit or academic use". They sell an API under separate
  terms. **Verdict:** download nothing; watching on their site to compare is ordinary use;
  monetizing anything taken from them is blocked.
- **Precision Nutrition** (terms updated May 12, 2026): no use "for any commercial purpose", no
  robots or crawlers, content only for using their service. **Verdict:** download nothing,
  use nothing; reading an article is the most it allows.
- **ACE** (`acefitness.org/legal/terms-of-use`): copying and downloading prohibited, personal
  viewing only, no commercial use without written consent. **Verdict:** the same.

So the reference numbers come from **peer-reviewed papers** (we restate their numbers and cite
them; we never copy their figures unless the paper's license allows it, as PLoS One's CC BY
does, with credit), and from our own recordings if we ever make them.
The coaching sites are, at most, something to look at to see whether our animation reads the way a coach expects. A demo is never taken
as correct: every key number is checked against the papers.

**Anything here that would block monetizing later:** OpenCap's service; MuscleWiki, PN and
ACE content; Fit3D without a commercial license; other people's videos, downloaded or traced;
Pose2Sim's whole-body model and possibly some RTMPose weights; Z-Anatomy (allowed
with credit, but share-alike, already planned). Everything else in the table is fine.

---

## 4. Rigging: from OpenSim to the figure

1. **One body, two skeletons that agree.** OpenSim's model is scaled so its bone lengths are
   the figure's bone lengths (`model/figure.json`). For other bodies, both are scaled the
   same way: the figure's bones grow or shrink along their length (the skin follows with the
   dual quaternion skinning already in use; fine within about 10 percent, checked by eye in
   stills, and beyond that the body list is limited).
2. **Calibration once:** both skeletons stand in the same neutral pose; the turn between each
   OpenSim body and the figure's bone is stored. After that, each frame is copied bone for bone:
   pelvis, femur, tibia, foot, toes, humerus, forearm, hand. OpenSim's spine (one or several
   joints, depending on the model) is shared over the figure's three spine bones by fixed
   shares. The forearm twist goes to the `twist` bone as now.
3. **Hands are ours, not OpenSim's:** OpenSim models have no fingers. The grip is solved on the
   figure: a grip point in the palm (set by hand once per rig and checked in a close-up
   still), the bar's line through it, the palm turned to face it, each finger closed until it
   touches the bar.
4. **Feet:** heels and toes held flat by contact rules in OpenSim (a foot plate on the floor),
   then copied; the figure's toes bend only if the definition says so.
5. **The bar** is part of the solve (a body in OpenSim welded to the hands, or resting on the
   traps for the squat), so it always moves with him, and every plate is a child of it.
6. **The trunks** are part of him: the same bone weights and the same squeeze as the skin they
   cover, so they stretch with the hips on every body, and nothing can come through them.
7. **Which way a limb faces** is stored with the calibration (kneecaps, shins, elbows), never
   guessed from the feet or the camera, so no limb can roll over when a joint bends far.
8. The same motion file drives the app (three.js) and Blender, through the one `retarget.py`
   output, so they can never disagree.

---

## 5. Checks: what is automatic and what needs a number from a person

### Automatic checks (run on every exercise × body × technique)
- **Joint positions and range of motion:** each joint's angle at each phase inside the range
  the definition gives (for example squat knee bend at the bottom); joints never past their
  limits for that body.
- **Facing:** kneecaps and shins point the way the toes do, within the definition's range, and
  no limb rolls suddenly between frames. This runs first: if it fails, the depth and contact numbers
  mean nothing.
- **Clothing:** no skin through the trunks and no holes in him, from any side, on every body.
- **Contact:** palm on the bar (bar's center within a bar radius plus 3 mm of the palm skin);
  fingers wrapped (each finger touching, thumb opposite); feet flat (heel and toe within 3 mm
  of the floor, not sliding more than 5 mm); on the bench, head, upper back and hips on the
  pad.
- **No clipping:** the bar against the skin, the body against the bench and rack, the hands
  against each other, measured on the real skin in Blender every frame. Allowed: touching (the
  deadlift bar on the shins), up to 5 mm of skin squash. Not allowed: anything more.
- **Balance:** the center of mass of him plus the bar over the middle of the foot, within a
  margin, the whole rep (standing lifts).
- **Bar path:** squat and deadlift, over mid foot within the definition's drift; bench, the J
  from shoulder line to the touch point and back.
- **Timing and smoothness:** each phase within its time range; stopping only where the
  definition says hold (this check alone would have caught the squat bug); a smoothness score
  (jerk) under a limit; no sudden jumps between frames.
- **The scene:** every plate moves with its bar; nothing in front of the camera.
- **Range:** the same checks over the whole body list and technique range (stance width, grip
  width, depth), not only the default. A failure names the body and the frame, with a still.

### Hand-set numbers (need a source or Vince's say)
The things a computer cannot decide: where the bar sits on the back, grip and stance widths,
the depth rule, the tempo and pause, the deadlift start, the bench touch point and elbow
angle, the tolerances on each check, the palm's grip point, the camera spots, the muscle tiers.
Each is written once in the definition with its paper. Starting numbers from the papers:

- **Squat and deadlift, at the hardest point of the lift (25 lifters in competition):** trunk
  about 41 degrees forward in the squat and 58 in the deadlift; thigh about 33 and 57 degrees
  from level. The squat moves hips and knees together; the deadlift does it in sequence
  (Hales et al. 2009).
- **High bar against low bar:** high bar has more knee bend, less hip bend, a more upright trunk
  and goes deeper (Glassbrook et al. 2017).
- **Depth:** deep squats are not more dangerous for the knee or spine when the technique is
  sound (Hartmann et al. 2013), so a full-depth default is fair.
- **Bench bar path:** the path changes with fatigue toward staying over the shoulder (Duffey and
  Challis 2007), so the J is a range, not one line.

---

## 6. The voice and the captions

**Kokoro-82M**: free, runs on the laptop with no account, Apache 2.0 weights, among the most
natural free voices (it led a public listening ranking when it came out; that claim is its
own, so we judge by ear). Several American and British male and female voices. It needs
espeak-ng installed (GPL; a tool on the laptop, so it puts no license on our audio).

The runner-up, **Piper**, is lighter but sounds more robotic, its engine is now GPL, and each
voice has its own license to check.

**Easy to swap:** one small module, `speak(text) -> audio file + the time of each word`. A paid
voice later means writing one new version of that module; nothing else changes.

**Captions** come from the script's own words (no guessing what was said), timed by the
voice's word times, placed in the safe area of a vertical video, in the notebook's type.

**Citation card:** authors, year, journal, DOI, shown while the study is spoken about.
**Faults card:** "What this study can't tell us", drafted from a fixed list and checked by a
person: how many people and who (trained or not, men or women), short or long term, what was
measured (EMG amplitude is not growth or strength), how EMG was normalized, whether it was
repeated by others, who paid for it.

---

## 7. Muscle highlights

- Three tiers per **phase** (going down, the pause, coming up): **primary, secondary,
  stabilizer**, each with the papers behind it in `evidence/muscles.toml`.
- Each muscle's evidence is labeled as one of: **measured** (surface EMG in a cited study),
  **review** (a systematic review agrees), or **model estimate** (OpenSim; always shown as
  "model estimate" on screen).
- The color shows the tier only. No percentages, no glow that grows with "activation", unless a
  study measured that muscle in that lift and the number is shown with its source.
- Surface EMG amplitude does not equal how much a muscle grows or how much force it makes
  (Vigotsky et al. 2018); the narration never claims more than that.

**Two places the app's current highlights disagree with the papers** (to fix in milestone 1):
- **Deadlift:** the app shows glutes, hamstrings and lower back as main, quads as helpers. A
  systematic review found erector spinae and quadriceps more active than gluteus maximus and
  biceps femoris in the deadlift (Martín-Fuentes et al. 2020).
- **Bench press:** the app shows chest, front delts and triceps all as main. A systematic review
  found pectoralis major and triceps similar and both higher than the front delt (Stastny et
  al. 2017), so the front delt is secondary.
- **Squat** stays close: quads and glutes main; the glutes' share grows with depth (Caterisano et
  al. 2002); a review of 18 studies found stance width and front against back squat change
  muscle activity little (Clark et al. 2012). The adductors are less well measured, so they are
  secondary (Vince agreed, Dec 22; done).

---

## 8. Milestones

Each one ends with stills or a video for you, a pull request, and the handoff updated.
Milestone 1 goes first because it fixes what you see today and sets the definitions that
everything after depends on.

### Milestone 1: the lifts right, and how they look
**Open:** the list at the top of this plan (legs, depth, trunks, metal, walls). The rest of this
list is done.
- Fix the three bugs in the app's current lifts (section 1), with new checks that would have
  caught them: palm contact measured on the skin, no stop except at holds, bar never inside
  the shins, every plate on its bar. Export the gym again for the plates.
- Correct the app's muscle highlights for the bench and deadlift (section 7).
- Write `squat.toml`, `bench.toml`, `deadlift.toml` and `sources.toml` with every number
  sourced, plus the body list.
- Install OpenSim and Pose2Sim on the laptop (with your OK on each download); read the model
  files' license terms and the pose weights' terms.

**What you check:** on your phone, the bench bar in his palm with fingers round it; the squat
one smooth motion, below parallel, kneecaps forward the whole way, a short pause at the bottom; the
trunks covering him in all three lifts; old-school metal and walls you can see in both looks; the deadlift bar touching but never
crossing the shins, every plate lifting. Read the three definitions: does each sound like how
you lift and coach it?

### Milestone 2: the motion solved from the definition
- `solve.py`: definition + body into OpenSim, out comes the motion: smooth, in balance, within
  joint limits, touching what it should. Squat first, then bench, then deadlift.
- Compare its joint angles, bar path and timing with the papers' numbers (section 5). Where they
  differ, decide together which the definition keeps.
- Collect the reference videos (section 3) and compare each lift with them by eye, from the same
  angles.
- **Only if we film or license footage:** run it through Pose2Sim and compare its joint angles too.

**What you check:** the solved skeleton from the front, side and three quarters, next to links to
the reference videos for the same angles; a table of its joint angles against the papers'.

**What this gives up:** without a recording there are no measurements of a real lifter of our own,
so the shorts say the motion is "built from published research", never "motion captured".

### Milestone 3: rigging
- Calibrate OpenSim to the figure; `retarget.py`; the grip solver; body variants by scaling the
  figure; the app and Blender both read the same motion files.

**What you check:** stills of three different bodies (short and stocky, tall with long femurs,
long arms) at the bottom of each lift; close-ups of both hands on the bar.

### Milestone 4: validation
- All the checks in section 5 over every body and technique in the range; `report.py` makes a
  page with graphs, stills of any failure, and the overall pass.
- The app's own checks read the same results.

**What you check:** the report, all passing. Then try breaking it: change one number (toes
straight forward, or a wide stance on a long-femur body) and see the checks catch it.

### Milestone 5: rendering and the first short
- Cameras as data (side, three quarters, close-ups); Eevee drafts in minutes; Cycles finals.
- Kokoro voice, captions, citation and faults cards, assembled in Blender's video editor.
- Render the squat, bench and deadlift videos in `videos/` again: the ones there were made before
  the fixes.
- One short end to end from a prompt: Claude drafts the script, you approve it, the pipeline
  makes the video.

**What you check:** the draft short on your phone: voice, captions readable, numbers correct,
under 60 seconds. Then the final.

**Honest about time:** Cycles took about 25 s a frame at 720 by 1280 on the laptop. A 45 second
short at 30 frames a second is 1,350 frames: about 9 hours. Eevee should be 1 to 3 s a frame,
under an hour. My suggestion: Eevee for every short, Cycles only for a special one.

### Later: a body that gives way (Vince, Dec 22)

His idea: in the videos the body should react to what it touches, "squishy" like a real person. The
first piece exists: the bar presses into the traps in the squat and lightly into the sternum on the
bench (`press` in `app/figure/lifts.js`). The next ones, in the order they would show most:

1. The back, glutes and thighs flattening a little on a bench or pad.
2. Skin meeting skin: calf against thigh at the bottom of a squat, arm against the side.
3. Muscle that shakes slightly when a weight lands or changes direction.

The first two can grow out of the same dent (a shape pressed in, the muscle swelling beside it).
The third wants a real soft body simulation, which belongs in the Blender renders, not the app.

### Milestone 6: muscle highlights
- `muscles.toml` with tiers by phase and evidence labels for the three lifts; the figure's parts
  colored by tier, phase by phase; the evidence line on screen; optional OpenSim estimates,
  always labeled.

**What you check:** each lift's highlights phase by phase against the table, and the labels on
screen.

**Then:** curl, overhead press, row, pull-up, lunge: a definition each, through the same
pipeline and checks.

---

## 9. How to record (the fallback, not planned now)

Only if the papers and the online videos are not enough for a lift (section 3).

- **Phones:** two iPhones on tripods (or something steady), landscape, 60 frames a second, 1080p,
  locked focus and exposure (hold on the screen until "AE/AF Lock"). A third phone helps
  but is not needed.
- **Where:** both about 3 to 4 m from the lifter, about hip height, one at 45 degrees to his front
  left and one at 45 degrees to his front right, so they see each other's blind side; the
  whole body and the whole bar in frame at all times, plates included. For the bench, the same
  but from either side of the bench, a little toward the feet, so the bar never hides the arms.
- **Calibration:** a printed checkerboard (Pose2Sim's, printed flat on stiff board, measured
  with a ruler), held in view of both phones at several places and angles before each set;
  then laid on the floor where the lifter stands, still, for a few seconds. Phones do not move
  after that; if one is bumped, calibrate again.
- **Clothing:** fitted shorts and a fitted shirt (or no shirt), different colors top and bottom,
  nothing loose; no belt or wraps for these takes; flat shoes or barefoot.
- **Light:** bright and even, no strong light behind the lifter.
- **Start each take:** stand still facing forward 3 seconds, arms a little out (the scaling
  pose); clap once (it lines up the two videos).
- **Reps:** a light warm-up weight, 3 sets of 3 reps each lift, at a steady controlled tempo
  with a clear short pause at the bottom of the squat; one set at a heavier weight you move
  well. Plates of the same size on both sides.
- **Consent:** if a friend lifts, they agree in writing that their recording is used for this
  and stays on the laptop.

---

## 10. Downloads this needs (each one asked for at the time)
Installed already: OpenSim 4.6 and Pose2Sim 0.10. Still to come: Kokoro-82M (pip,
from the official `hexgrad/Kokoro-82M` page only) and espeak-ng (Windows installer),
faster-whisper (only if needed), the ANSUR II tables (public). Pose2Sim's pose model only if we film
or license footage.

## Sources read for this plan
- OpenCap terms: https://www.opencap.ai/terms-conditions
- MuscleWiki terms: https://musclewiki.com/terms
- Precision Nutrition terms: https://www.precisionnutrition.com/terms-of-use
- ACE terms: https://www.acefitness.org/legal/terms-of-use/
- Fit3D: https://fit3d.imar.ro/ ; its license: https://fit3d.imar.ro/legal
- Pose2Sim: https://github.com/perfanalytics/pose2sim ; OpenSim: https://github.com/opensim-org/opensim-core ;
  opencap-core: https://github.com/opencap-org/opencap-core ; MediaPipe: https://github.com/google-ai-edge/mediapipe ;
  DeepLabCut: https://github.com/DeepLabCut/DeepLabCut ; Anipose: https://github.com/lambdaloop/anipose ;
  Kokoro: https://huggingface.co/hexgrad/Kokoro-82M ; Piper: https://github.com/OHF-Voice/piper1-gpl ;
  Rajagopal model: https://simtk.org/home/full_body ; deep flexion model: https://simtk.org/projects/model-high-flex
- Papers (found through PubMed):
  - Hales et al. 2009, J Strength Cond Res: https://doi.org/10.1519/JSC.0b013e3181bc1d2a
  - Glassbrook et al. 2017, J Strength Cond Res: https://doi.org/10.1519/JSC.0000000000002007
  - Hartmann et al. 2013, Sports Med: https://doi.org/10.1007/s40279-013-0073-6
  - Duffey and Challis 2007, J Strength Cond Res: https://doi.org/10.1519/R-19885.1
  - Martín-Fuentes et al. 2020, PLoS One: https://doi.org/10.1371/journal.pone.0229507
  - Stastny et al. 2017, PLoS One: https://doi.org/10.1371/journal.pone.0171632
  - Escamilla et al. 2002, Med Sci Sports Exerc: https://doi.org/10.1097/00005768-200204000-00019
  - Caterisano et al. 2002, J Strength Cond Res (PMID 12173958)
  - Lehman 2005, J Strength Cond Res: https://doi.org/10.1519/R-15024.1
  - Clark et al. 2012, J Strength Cond Res: https://doi.org/10.1519/JSC.0b013e31822d533d
  - Vigotsky et al. 2018, Front Physiol: https://doi.org/10.3389/fphys.2017.00985
