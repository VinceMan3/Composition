# Tools

Everything here is for building and checking the app. None of it ships; the
app itself still needs no build step.

| File | What it does |
| --- | --- |
| `check-all.py` | Runs every check on the app and the preview, many at a time (under three minutes) |
| `ios/drive.py` | Taps and drags through the app in an iPhone simulator's own Safari, on a Mac that GitHub lends us |
| `phone.py` | Shows the app on your phone over the home Wi-Fi |
| `test/run.py` | The full set of checks (577 at last count), run in a real browser |
| `test/common.py` | Shared setup for the checks: fonts, error capture, screenshots |
| `build-preview.py` | Packs the app into one page for a Claude preview, in `tools/preview/` |
| `serve.sh` | Starts the two local servers the checks use |
| `art/ink.py` | Lifts pen ink off a photo of ruled paper (used for the hand sketches) |
| `art/badges.py` | Draws the earned stickers and makes them enamel, cloth, card or steel (`art/materials.py`) |
| `art/stickers3d.py` | Makes the four stickers that come with the notebook as real things, in Blender |
| `art/notebook/` | Makes the pieces of the notebook: cover, pages, steel wire, raised letters (`make.py`) |
| `art/coffee.py` | The ring a coffee mug left on the Notebook page |
| `art/textures.py` | Makes the paper and cover textures |
| `art/icon.py` | Draws the home-screen icon |
| `art/musclemap.py` | Draws the muscle map, front and back, in graphite, with every muscle split into its parts (needs `shapely`) |

## Setup, once

    cd tools && npm install && cd ..
    pip install playwright numpy pillow shapely --break-system-packages   # if missing

### On Windows (Vince's laptop)

Set up on Dec 18. Python's packages live in `%USERPROFILE%\.venvs\composition`
and Node in `%USERPROFILE%\.venvs\node`, both outside the project. `python3`
does not work on this computer, so call that Python by its full name:

    $env:Path = "$env:USERPROFILE\.venvs\node;$env:Path"
    & "$env:USERPROFILE\.venvs\composition\Scripts\python.exe" tools/check-all.py
    & "$env:USERPROFILE\.venvs\composition\Scripts\python.exe" tools/phone.py

## Running the checks

The quick way, everything at once:

    python3 tools/check-all.py

While building, add words to run only the sections with those words in their
names: `python3 tools/check-all.py stickers "3D"`. Sections marked "alone"
measure speed, so they run last with nothing else going on.

The checks for Safari need its engine once: `python -m playwright install webkit`.
Without it they print SKIP.

Or one after another.

From the repository root:

    python3 tools/build-preview.py
    sh tools/serve.sh
    python3 tools/test/run.py                                          # the app, port 8770
    python3 tools/test/run.py http://127.0.0.1:8771/_local.html /tmp/p  # the preview, port 8771

Every line prints PASS or FAIL. Screenshots land in `tools/test/shots/`
(not kept in git). Browser contexts block the offline worker except in the
offline check, which is skipped for the preview.

### In real iPhone Safari

Push a branch whose name starts with `ios` (or press Run on the Actions tab of
the repository). `.github/workflows/iphone.yml` starts an iPhone 12 simulator,
`tools/ios/drive.py` taps and drags with Apple's own touches, and the pictures and
films can be downloaded from the run. It is a simulator: right for what a tap
does and how things look, but a Mac's speed is not a phone's speed.

## Muscle map art

The app shows the muscle map as layers in `art/`: `muscle-<view>-shade.webp`
and `-ink.webp` (black stencils the app colors with `--map-shade` and
`--map-ink`) and `muscle-<view>-map.svg` (tap shapes and sheen).

They are made from 3D models by the scripts in `tools/art/3d/` (see the
README there): render the reshaped, posed figure in Blender, turn the renders
into graphite (`npr.py`), then `build.py` maps every model muscle to one of
the 46 parts, traces the tap shapes and writes the layers.

The first, hand-coded drawing (`tools/art/musclemap.py`, kept in
`tools/art/drawings/`, with `tools/art/mapimages.py`) is no longer used.

## Looking it over

`python tools/shots.py out.png look:garage tab:map shot` opens the app on a pretend phone with a few months of pages in it and saves pictures. Steps run in order: `look:` `tab:` `click:` `wait:` `size:320x568` `shot`.
