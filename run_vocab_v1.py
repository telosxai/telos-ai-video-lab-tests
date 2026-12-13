#!/usr/bin/env python3
import os, json, base64, time, subprocess, urllib.request, urllib.error, sys
base = os.path.expanduser("~/cohere-test/round2_v1")
vocab = ["ElevenLabs","Kling","CapCut","HyperFrames","Remotion","MoneyPrinterTurbo","Cohere","Transcribe","mlx-audio","M4 Pro","Gemini","Draw Things","Z-Image Turbo","Nano-Edge","Kokoro","Speechify","Submagic","MuseFlow","InVideo","Pictory","HeyGen","Synthesia","Opus Clip","Descript"]
tests = [
    ("tool_names", os.path.join(base, "tool_names_v1.wav")),
    ("multi_noisy", os.path.join(base, "multi_noisy_v1.wav")),
]
for name, path in tests:
    out = os.path.join(base, f"cohere_{name}_vocab_v1")
    t0 = time.time()
    cmd = [os.path.expanduser("~/cohere-test/.venv/bin/python"), "-m", "mlx_audio.stt.generate",
           "--model", "mlx-community/cohere-transcribe-2.0-nano-6bit",
           "--audio", path, "--output-path", out, "--format", "json", "--language", "en",
           "--context", ", ".join(vocab)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    print(f"COHERE_VOCAB {name} rc={r.returncode} seconds={time.time()-t0:.2f}")
    try:
        print(json.load(open(out + ".json"))["text"])
    except Exception as e:
        print("read fail", e, (r.stdout or "")[-800:], (r.stderr or "")[-800:])
key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
if not key:
    print("NO_KEY"); sys.exit(2)
for name, path in tests:
    data = open(path, "rb").read()
    cfg = {"wordTimestamp": True, "languageCodes": ["en-US"], "mode": "VERBATIM", "customVocabulary": vocab}
    if name == "multi_noisy":
        cfg["diarization"] = True
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(data).decode()}}]}],
            "generationConfig": {"temperature": 0, "audioTranscriptionConfig": cfg}}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-transcribe-1:generateContent",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key}, method="POST")
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            rj = json.loads(resp.read().decode())
        out = os.path.join(base, f"gemini_{name}_vocab_v1.json")
        open(out, "w").write(json.dumps(rj, indent=2, ensure_ascii=False))
        parts = rj["candidates"][0]["content"]["parts"]
        print(f"GEMINI_VOCAB {name} seconds={time.time()-t0:.2f} parts={len(parts)}")
        print(" ".join(p.get("text", "") for p in parts))
    except urllib.error.HTTPError as e:
        print(f"GEMINI_VOCAB {name} FAIL http={e.code} {e.read().decode(errors='replace')[:800]}")
