#!/bin/bash
# ZONOS3-Mini on Colab T4 — fast path: download the prebuilt cache (~1.3 GB) and start the server on :1919
# instead of the ~55 min rust + CUDA compile.
set -e
CACHE_URL="https://github.com/eiigen/zonos3-mini-cache/releases/download/v1/z3cache.tar"
cd /content
if [ ! -x /content/z3cache/build/zonos3-server ]; then
  echo "downloading cache ..."
  curl -L --retry 3 -o /content/z3cache.tar "$CACHE_URL"
  tar -xf /content/z3cache.tar -C /content
fi
cd /content/z3cache
export LD_LIBRARY_PATH="$PWD/build/ggml/src:$PWD/build/ggml/src/ggml-cuda:/usr/lib64-nvidia:/usr/local/cuda-13.0/compat:${LD_LIBRARY_PATH:-}"
pkill -f zonos3-server 2>/dev/null || true
nohup ./build/zonos3-server gguf/backbone-ptq.gguf \
  --zac gguf/zac-keep2.gguf --spk-encoder gguf/spk-encoder.gguf \
  --steer gguf/steer.gguf --tts-default-voices-dir gguf/voices \
  --gpu --port 1919 > /content/zonos.log 2>&1 &
echo "server PID $!"
for i in $(seq 1 60); do
  sleep 3
  if curl -fsS -m 3 http://127.0.0.1:1919/v2/health >/dev/null 2>&1; then echo "HEALTH OK after $((i*3))s"; break; fi
  if ! pgrep -f zonos3-server >/dev/null; then echo "SERVER DIED"; tail -20 /content/zonos.log; exit 1; fi
done
curl -sS -m 5 http://127.0.0.1:1919/v2/health; echo
