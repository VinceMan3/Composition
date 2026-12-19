# The feel pass: plan

Status: approved by Vince Dec 17 (one small overshoot, new moves stay silent, no buzz) and built in PR #20. The sampler page step was skipped: the phone preview is the sampler.

The goal, in Vince's words: squishy, smooth, glossy, tangible, like Apple's own apps, without losing the notebook.

## The idea
Everything on the page is a real thing: a sticker, a pencil tab, a button pressed into card stock. So each thing moves the way that thing would. Paper things slide, lift and settle. Buttons give under the thumb and spring back. Nothing floats or glows on its own.

## What each of his examples became
1. **Toggle squash**: sound, look and unit switches: the knob squashes as it travels and lands with a small bounce.
2. **Tap pill glide**: the Explore / This week switch, the plan and lift chips, and the five tabs: one highlighter swipe slides to what you tapped instead of blinking off and on.
3. **Magnetic button**: only the big buttons (File this page, Add a lift). On a phone there is no pointer to pull toward, so the button leans a little toward your thumb while you hold it, then springs back.
4. **Button to progress**: Make a backup, Save the file, Spreadsheet, Save the max, Weigh in: the button itself fills like a pencil stroke, then draws a check. Only as long as the work really takes, never a fake wait.
5. **Origin-aware menu**: the muscle card, the Pose list and a big progress photo grow out of the spot you tapped and shrink back into it.
6. **Velocity tilt**: stickers on the cover and the muscle card lean with how fast you drag them, then settle.
7. **Search expand**: the notebook and lift library find boxes start as a magnifying glass and stretch open.
8. **Skeleton handoff**: only where something really loads: progress photos and the 3D figure. Faint pencil outlines that the real thing inks over.

**Gloss:** a soft shine that moves across stickers, the muscle card and the maroon total as you tilt or drag them. Paper stays matte.

## What stays the same
- Page turns and the cover curl, at the speeds already approved.
- Reduced motion: anyone who asks their phone for less motion gets plain, quick changes.
- Nothing slows down logging a set. Everything answers the instant you touch it; the spring happens after.

## Where it lives
`app/feel.js` and `styles/feel.css` (loaded last); the spring `--spring` in `styles/motion.css`. No outside libraries.

## His answers (Dec 17)
1. Bounce: one small overshoot.
2. Sounds for the new moves: no, keep them silent.
3. Buzz on big moments: no.
