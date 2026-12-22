import base64, json, os, sys, time, urllib.request, urllib.error

path = sys.argv[1]
prompt = sys.argv[2] if len(sys.argv) > 2 else "Transcribe literalmente todo el texto visible de la captura. No resumas."
models = [
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
    "openrouter/free",
    "meta/muse-ember-1.1:free",
]
b64 = base64.b64encode(open(path, "rb").read()).decode()
for intento in range(3):
    for m in models:
        payload = {"model": m, "max_tokens": 2500,
                   "messages": [{"role": "user", "content": [
                       {"type": "text", "text": prompt},
                       {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}]}]}
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions", data=json.dumps(payload).encode(),
            headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"], "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=100) as r:
                d = json.load(r)
            c = (d.get("choices") or [{}])[0].get("message", {}).get("content")
            if c and len(c.strip()) > 20:
                print("=== OK", m)
                print(c)
                sys.exit(0)
            print("· vacio", m, flush=True)
        except urllib.error.HTTPError as e:
            print("· http", e.code, m, flush=True)
        except Exception as e:
            print("· err", m, str(e)[:60], flush=True)
        time.sleep(2)
    time.sleep(6)
print("SIN OCR")
