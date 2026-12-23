"""The voice for the shorts: python tools/video/speak.py motion/scripts/squat-depth.toml out [voice] [speed]

Reads each `say` line of a script aloud with Kokoro (free, runs on this computer, Apache 2.0) and writes
out/<script>-<voice>.wav, and a .json beside it with when every word is said, for the captions.
Kokoro has its own folder, so run it with %USERPROFILE%/.venvs/voice/Scripts/python.exe.
To set that up again: Python 3.11, then pip install torch==2.8.0 kokoro soundfile. (torch 2.16 is too new
for one of its helpers; espeak-ng comes with it.)
The American men: am_michael, am_fenrir, am_puck, am_adam, am_echo, am_eric, am_liam, am_onyx.
To change to another voice program later, only speak() needs a new version."""
import sys, os, json, re, tomllib, warnings
import numpy as np, soundfile as sf
warnings.filterwarnings('ignore')
RATE = 24000
GAP = 0.32      # a breath between the parts, in seconds
_talker = None


def speak(text, voice='am_michael', speed=1.0):
    """The sound of the text, and its words: [word, starts, ends] in seconds."""
    global _talker
    if _talker is None:
        from kokoro import KPipeline
        _talker = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')
    sound, words, t = [], [], 0.0
    for r in _talker(text, voice=voice, speed=speed, split_pattern=None):
        for w in r.tokens or []:
            if not re.search(r'\w', w.text):      # a comma or a full stop goes with the word before it
                if words: words[-1][0] += w.text
                continue
            if w.start_ts is None: raise ValueError(f'no time for the word {w.text!r}')
            words.append([w.text, round(t + w.start_ts, 3), round(t + w.end_ts, 3)])
        a = r.audio.numpy(); sound.append(a); t += len(a) / RATE
    return np.concatenate(sound), words


if __name__ == '__main__':
    script, out = sys.argv[1:3]; voice = sys.argv[3] if len(sys.argv) > 3 else 'am_michael'; speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    parts = [p['say'] for p in tomllib.load(open(script, 'rb'))['part']]
    sound, said, t = [], [], 0.0
    for text in parts:
        a, words = speak(text, voice, speed)
        said.append({'say': text, 'starts': round(t, 3), 'ends': round(t + len(a) / RATE, 3), 'words': [[w, round(t + b, 3), round(t + e, 3)] for w, b, e in words]})
        gap = np.zeros(int(GAP * RATE), a.dtype); sound += [a, gap]; t += (len(a) + len(gap)) / RATE
    os.makedirs(out, exist_ok=True); name = os.path.join(out, f'{os.path.splitext(os.path.basename(script))[0]}-{voice}')
    sf.write(name + '.wav', np.concatenate(sound), RATE)
    json.dump({'voice': voice, 'speed': speed, 'seconds': round(t, 2), 'parts': said}, open(name + '.json', 'w', encoding='utf-8'), indent=1)
    print(voice, round(t, 1), 'seconds,', sum(len(p['words']) for p in said), 'words')
