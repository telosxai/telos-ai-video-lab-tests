# EP01 — Cohere Transcribe 2.0 vs Gemini Transcribe 1
Video: [YouTube link at publish] · Website scorecard: https://telosxai.github.io · X thread: https://x.com/teloslab
Measured 2026-12-12 on M4 Pro Mac mini (Mac16,11). Same audio both tools.
- Clean narration 60.07s: normalized transcripts identical 152/152, timestamp mean delta 0.046s. Cohere Nano 6-bit pure 0.99s local $0. Gemini API 3.96s.
- Prompt-mode trap: Gemini text-prompt call truncated last ~10s, no error. Use audioTranscriptionConfig.
- Tool names 33.62s: Cohere Cohere/Kokoro correct; Gemini Coherence/Cocoro; both ElevenLabs -> 11 labs. Gemini first request 503, retry 2.12s.
- Chinese 14.4s: both perfect.
- Noisy 2-speaker ~17.6s: Gemini diarization spk0/1/0 correct; Cohere no labels, finish/published errors; Gemini Cocoro x2.
- 24-word vocabulary: Gemini perfect brand names both audios; Cohere --context output unchanged.
Verdict: Cohere USE own narration. Gemini USE meetings/unknown speakers with vocabulary list.
Scripts read GEMINI_API_KEY from environment. No keys in repo.
