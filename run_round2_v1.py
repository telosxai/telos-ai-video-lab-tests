#!/usr/bin/env python3
import os, json, base64, time, subprocess, urllib.request, urllib.error, sys
base = os.path.expanduser("~/cohere-test/round2_v1")
tests = [
    ("tool_names", os.path.join(base, "tool_names_v1.wav"), "en", "en-US", False),
    ("chinese", os.path.expanduser("~/cohere-test/john_clone_chinese_test1.wav"), "zh", "cmn-Hans-CN", False),
    ("multi_noisy", os.path.join(base, "multi_noisy_v1.wav"), "en", "en-US", True),
]
# Cohere
for name, path, lang, glang, diar in tests:
    out = os.path.join(base, f"cohere_{name}_v1")
    t0 = time.time()
    cmd = [os.path.expanduser("~/cohere-test/.venv/bin/python"), "-m", "mlx_audio.stt.generate",
           "--model", "mlx-community/cohere-transcribe-2.0-nano-6bit",
           "--audio", path, "--output-path", out, "--format", "json", "--language", lang]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    print(f"COHERE {name} rc={r.returncode} seconds={time.time()-t0:.2f}")
    print((r.stdout or "")[-1500:])
    if r.returncode != 0:
        print((r.stderr or "")[-1500:])
# Gemini
key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
if not key:
    print("NO_KEY"); sys.exit(2)
for name, path, lang, glang, diar in tests:
    data = open(path, "rb").read()
    cfg = {"wordTimestamp": True, "languageCodes": [glang], "mode": "VERBATIM"}
    if diar:
        cfg["diarization"] = True
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(data).decode()}}]}],
            "generationConfig": {"temperature": 0, "audioTranscriptionConfig": cfg}}
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-transcribe-1:generateContent"
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key}, method="POST")
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            rj = json.loads(resp.read().decode())
        dt = time.time() - t0
        out = os.path.join(base, f"gemini_{name}_v1.json")
        open(out, "w").write(json.dumps(rj, indent=2, ensure_ascii=False))
        parts = rj["candidates"][0]["content"]["parts"]
        text = " ".join(p.get("text", "") for p in parts)
        speakers = []
        for p in parts:
            at = p.get("audioTranscription", {})
            if at.get("speakerLabel") or at.get("speaker_label"):
                speakers.append(at.get("speakerLabel") or at.get("speaker_label"))
        print(f"GEMINI {name} seconds={dt:.2f} parts={len(parts)} speakers={speakers}")
        print(text)
    except urllib.error.HTTPError as e:
        print(f"GEMINI {name} FAIL http={e.code} {e.read().decode(errors='replace')[:800]}")
