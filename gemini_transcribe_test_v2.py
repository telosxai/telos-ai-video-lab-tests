#!/usr/bin/env python3
import os, sys, json, base64, time, urllib.request, urllib.error
key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
if not key:
    print("NO_KEY"); sys.exit(2)
path = os.path.expanduser("~/cohere-test/test60.wav")
data = open(path, "rb").read()
b64 = base64.b64encode(data).decode()
variants = [
    ("config_audioTranscriptionConfig", {
        "contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": b64}}]}],
        "generationConfig": {"temperature": 0, "audioTranscriptionConfig": {"wordTimestamp": True, "languageCodes": ["en-US"], "mode": "VERBATIM"}}
    }),
    ("config_audio_transcription_config", {
        "contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": b64}}]}],
        "generationConfig": {"temperature": 0, "audio_transcription_config": {"word_timestamp": True, "language_codes": ["en-US"], "mode": "VERBATIM"}}
    }),
    ("no_prompt_no_config", {
        "contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": b64}}]}],
        "generationConfig": {"temperature": 0}
    }),
]
for name, body in variants:
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-transcribe-1:generateContent"
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key}, method="POST")
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            resp = json.loads(r.read().decode())
        dt = time.time() - t0
        out = os.path.expanduser(f"~/cohere-test/gemini_v2_{name}.json")
        open(out, "w").write(json.dumps(resp, indent=2))
        parts = []
        try:
            parts = resp["candidates"][0]["content"]["parts"]
        except Exception:
            pass
        print(f"OK {name} seconds={dt:.2f} parts={len(parts)} saved={out}")
        for i, p in enumerate(parts):
            print(f" part{i} keys={list(p.keys())}")
            if "text" in p:
                print(" TEXT:", p["text"][:2000])
            for k, v in p.items():
                if k != "text":
                    s = json.dumps(v)[:2000]
                    print(f" {k}: {s}")
        break
    except urllib.error.HTTPError as e:
        print(f"FAIL {name} http={e.code} {e.read().decode(errors='replace')[:800]}")
    except Exception as e:
        print(f"FAIL {name} {type(e).__name__} {e}")
