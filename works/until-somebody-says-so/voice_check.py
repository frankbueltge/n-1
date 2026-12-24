#!/usr/bin/env python3
"""Prediction 10: a speech recogniser that has not been told the text (Whisper small.en through faster-whisper) writes down the twelve recordings. Words right, of all words, case and punctuation aside. Writes voice_check.json."""
import json, os, re, difflib, subprocess
import numpy as np
from faster_whisper import WhisperModel
HERE = os.path.dirname(os.path.abspath(__file__)); m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=3); D = json.load(open(os.path.join(HERE, "data.json")))["orders"]
norm = lambda t: re.sub(r"[^a-z ]+", " ", t.lower().replace("\u2588", " ").replace("'", "").replace("-", " ")).split()
hear = lambda n: np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(HERE, "voice", "%02d.mp3" % n), "-f", "f32le", "-ar", "16000", "-ac", "1", "-"], capture_output=True, check=True).stdout, dtype="float32")
res, R, T = [], 0, 0
for n, o in enumerate(D, 1):
    h = " ".join(s.text for s in m.transcribe(hear(n), beam_size=5)[0]); a, b = norm(o["word"]), norm(h)
    r = sum(x.size for x in difflib.SequenceMatcher(None, a, b, False).get_matching_blocks()); res.append({"n": n, "words": len(a), "right": r, "heard": h.strip()}); R += r; T += len(a); print(res[-1], flush=True)
json.dump({"recogniser": "Whisper small.en", "words": T, "right": R, "share": round(R / T, 4), "each": res}, open(os.path.join(HERE, "voice_check.json"), "w"), indent=1); print(R, T, R / T)
