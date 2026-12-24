#!/usr/bin/env python3
"""The machine's voice of the work: reads out the twelve sentences that were written into cancels (data.json). A block, where a name or place is left out, is silence.
Voice: Kokoro-82M (open weights, Apache 2.0), run locally, no service. Setup: pip install kokoro soundfile, torch 2.7, ffmpeg. Usage: python voice.py <scratch>   writes voice/01.mp3 ... 12.mp3
Only the reading is prepared here: words in capitals are read as words, not spelled, and a full stop is added where the text runs two sentences together."""
import json, os, re, sys, subprocess
import numpy as np, soundfile as sf, torch
from kokoro import KPipeline
torch.set_num_threads(2); torch.manual_seed(30)
HERE = os.path.dirname(os.path.abspath(__file__)); B = "\u2588"; RATE = 24000
def spoken(t):
    t = re.sub(r"\b[A-Z][A-Z]+(?:-[A-Z]+)*\b", lambda m: m.group().lower(), t).replace("sheriffs", "sheriff's")
    t = re.sub(r"(Police) (The threat)", r"\1. \2", t); t = re.sub(r"(Shelter in place) (Check)", r"\1. \2", t); t = re.sub(r"(has concluded) (Check)", r"\1. \2", t); t = re.sub(r"(Police|Department|Office|office)(?::| -)", r"\1.", t)
    return [re.sub(r"^\W+$", "", x).strip(" .") + ("." if x.rstrip().endswith(".") else "") if x.strip(" .") else "" for x in t.split(B)]
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); os.makedirs(os.path.join(HERE, "voice"), exist_ok=True); pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    sil = lambda s: np.zeros(int(s * RATE), dtype="float32")
    for n, o in enumerate(json.load(open(os.path.join(HERE, "data.json")))["orders"], 1):
        parts, a = spoken(o["word"]), [sil(.15)]
        for k, x in enumerate(parts):
            if k: a.append(sil(.85))
            if x: a += [r.audio.numpy() for r in pipe(x, voice="af_heart", speed=.9)]
        a = np.concatenate(a + [sil(.3)]); a *= .7 / abs(a).max(); w = os.path.join(out, "%02d.wav" % n); sf.write(w, a, RATE)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-ac", "1", "-b:a", "56k", os.path.join(HERE, "voice", "%02d.mp3" % n)], check=True); print(n, round(len(a) / RATE, 1), "s |", " [] ".join(parts), flush=True)
