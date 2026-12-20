# ZONOS3-Mini — prebuilt Colab T4 cache

The ZONOS3-Mini ggml CUDA server (https://github.com/Zyphra/ZONOS3-Mini, weights `Zyphra/ZONOS3-Mini`, Apache-2.0)
takes ~55 min to build on a Colab T4 (2 vCPU: rust + cmake CUDA sm_75). This repo caches the result.

**Release asset `v1 / z3cache.tar`** (1.29 GB, sha256 `af3f7e7f0102ac5f3113d866198e732cccdca0bcd9f7e9f897969e5fcd2c9311`):
- `z3cache/gguf/` — `backbone-ptq.gguf`, `zac-keep2.gguf`, `spk-encoder.gguf`, `steer.gguf`, `voices/` (27 default voices incl. `Jett_en-energetic_M_1.wav`)
- `z3cache/build/` — `zonos3-server` + `libggml*.so*` + `libggml-cuda.so*` (built on the Colab Ubuntu 22.04 image, CUDA 13, `-DCMAKE_CUDA_ARCHITECTURES=75`, T4)

## Use on a fresh Colab T4 (~1–2 min)
```bash
curl -LO https://raw.githubusercontent.com/eiigen/zonos3-mini-cache/main/z3_fast.sh
bash z3_fast.sh          # downloads the release asset to /content/z3cache, starts server on 127.0.0.1:1919
```
Manual equivalent (note `LD_LIBRARY_PATH` must include the driver dir `/usr/lib64-nvidia`):
```bash
cd /content && curl -L -o z3cache.tar https://github.com/eiigen/zonos3-mini-cache/releases/download/v1/z3cache.tar && tar -xf z3cache.tar
cd /content/z3cache
export LD_LIBRARY_PATH="$PWD/build/ggml/src:$PWD/build/ggml/src/ggml-cuda:/usr/lib64-nvidia:/usr/local/cuda-13.0/compat"
./build/zonos3-server gguf/backbone-ptq.gguf --zac gguf/zac-keep2.gguf --spk-encoder gguf/spk-encoder.gguf \
  --steer gguf/steer.gguf --tts-default-voices-dir gguf/voices --gpu --port 1919
```

## API cheatsheet (actual server routes, v0.4.7)
- `GET /v2/health` → `{"status":"ok"}`
- `GET /v2/speakers` → list; default voice `Jett en energetic M 1` (`Jett_en-energetic_M_1.wav`) has id `default_c95cf57259ed7313` (look up by label)
- `GET /v2/controls` → directions; **controls are namespaced**: `emotions.angry`, `emotions.sad`, `emotions.happy`, `emotions.scared`, `emotions.serene` (calm), `emotions.confused`, `mood.arousal`, `mood.valence`, `mood.clarity`, `delivery.loud`, `delivery.whisper`, `delivery.tempo`, `delivery.conversational`, `disfluency.disfluent`, `expressive.expressive`, `pitch.pitch`, `accents_en.british`, ... (the short UI ids `angry`, `pace`, `lively` are rejected — map them: projection→`delivery.loud`/`delivery.whisper`, pace→`delivery.tempo`, lively→`expressive.expressive`, chatty→`delivery.conversational`, hesitant→`disfluency.disfluent`)
- `POST /v1/audio/speech` (OpenAI-compatible): `{"model":"zonos3-mini","input":"...","voice":"<speaker id>","response_format":"wav","controls":{...}}` (header `X-TTS-Session-ID: <uuid>` recommended). `POST /v2/generate` uses `text` + `speaker_embedding_id` instead.
- Measured on T4: 6.1 s audio in 1.5 s (no controls), 2.4 s audio in 0.5 s (angry controls) → 3–4× realtime.
- `z3_say.py` in this repo wraps the lookup + request: `python3 z3_say.py "text" out.wav Jett '{"emotions.angry":3.2}'`
