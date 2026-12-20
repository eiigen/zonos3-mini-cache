#!/usr/bin/env python3
"""z3_say.py — minimal ZONOS3-Mini client for the server on http://127.0.0.1:1919
usage: python3 z3_say.py "text" out.wav [speaker-substring=Jett] [controls-json]
controls use /v2/controls direction names, e.g. {"emotions.angry":3.2,"mood.arousal":2.5,"delivery.loud":2.0}
"""
import sys, json, urllib.request, urllib.error, time
base = 'http://127.0.0.1:1919'
text = sys.argv[1] if len(sys.argv) > 1 else "I told you already! I. Am. NOT. Your Friend! So STOP BOTHERING ME!"
out = sys.argv[2] if len(sys.argv) > 2 else '/content/out.wav'
want = sys.argv[3] if len(sys.argv) > 3 else 'Jett'
controls = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {
    "emotions.angry": 3.2, "mood.arousal": 2.5, "mood.valence": -1.0,
    "delivery.loud": 2.0, "delivery.tempo": 1.0, "expressive.expressive": 6.0}
sp = json.load(urllib.request.urlopen(base + '/v2/speakers'))
voice = next((s['id'] for s in sp.get('speakers', [])
              if want.lower() in (' '.join([s.get('label', ''), str(s.get('original_name', '')), s.get('id', '')])).lower()), None)
if not voice:
    raise SystemExit('speaker not found; labels: ' + ', '.join(s.get('label', '') for s in sp.get('speakers', [])[:12]))
payload = {"model": "zonos3-mini", "input": text, "voice": voice, "response_format": "wav", "controls": controls}
req = urllib.request.Request(base + '/v1/audio/speech', data=json.dumps(payload).encode(),
                             headers={'Content-Type': 'application/json', 'X-TTS-Session-ID': '11111111-2222-3333-4444-555555555555'})
t0 = time.time()
try:
    with urllib.request.urlopen(req, timeout=300) as r:
        data = r.read()
except urllib.error.HTTPError as e:
    raise SystemExit('HTTP %d: %s' % (e.code, e.read()[:400]))
open(out, 'wb').write(data)
print('saved %s (%d bytes) in %.2fs' % (out, len(data), time.time() - t0))
