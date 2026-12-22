import base64, json, os, sys, urllib.request

path = sys.argv[1]
model = sys.argv[2] if len(sys.argv) > 2 else "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free"
prompt = sys.argv[3] if len(sys.argv) > 3 else "Transcribe literalmente TODO el texto visible de la captura, en orden: pregunta, opciones y cualquier otro texto. No resumas."

b64 = base64.b64encode(open(path, "rb").read()).decode()
payload = {
    "model": model,
    "max_tokens": 3000,
    "messages": [{"role": "user", "content": [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}]}],
}
req = urllib.request.Request(
    "https://openrouter.ai/api/v1/chat/completions",
    data=json.dumps(payload).encode(),
    headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"], "Content-Type": "application/json"},
)
with urllib.request.urlopen(req, timeout=110) as r:
    d = json.load(r)
c = (d.get("choices") or [{}])[0].get("message", {}).get("content")
print(c if c else "VACIO " + json.dumps(d)[:200])
