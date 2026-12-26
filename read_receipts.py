"""Ask a model to read receipt pictures and save its answers.

usage: read_receipts.py PICS_DIR OUT.json --backend claude|ollama --model NAME [--kinds clear,blur5] [--limit 30] [--prompt FILE] [--jobs 4]
"""
import argparse, base64, concurrent.futures as cf, json, os, re, subprocess, tempfile, time, urllib.request
from pathlib import Path

HOST = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")


def ollama(model, prompt, png):
    body = {"model": model, "stream": False, "think": False, "options": {"num_ctx": 8192},
            "messages": [{"role": "user", "content": prompt, "images": [base64.b64encode(png).decode()]}]}
    req = urllib.request.Request(HOST + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["message"]["content"]


def claude(model, prompt, png):
    msg = {"type": "user", "message": {"role": "user", "content": [
        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": base64.b64encode(png).decode()}},
        {"type": "text", "text": prompt}]}}
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE")}
    with tempfile.TemporaryDirectory() as empty:
        p = subprocess.run(["claude", "-p", "--model", model, "--restricted", "--strict-mcp-config", "--tools", "",
                            "--disable-slash-commands", "--no-session-persistence", "--input-format", "stream-json",
                            "--output-format", "stream-json", "--verbose"],
                           input=json.dumps(msg) + "\n", capture_output=True, text=True, cwd=empty, env=env, timeout=300)
    for line in p.stdout.splitlines():
        d = json.loads(line)
        if d.get("type") == "result" and not d["is_error"]:
            return d["result"]
    raise RuntimeError(p.stdout[-300:] + p.stderr[-300:])


def parse(text):
    m = re.search(r"\{.*\}", text, re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except ValueError:
        return None


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("pics", type=Path); a.add_argument("out", type=Path)
    a.add_argument("--backend", choices=["claude", "ollama"], required=True); a.add_argument("--model", required=True)
    a.add_argument("--kinds", default="clear,blur5"); a.add_argument("--limit", type=int, default=30)
    a.add_argument("--prompt", type=Path, default=Path(__file__).with_name("prompt.txt")); a.add_argument("--jobs", type=int, default=1)
    a = a.parse_args()
    prompt, ask = a.prompt.read_text(), {"claude": claude, "ollama": ollama}[a.backend]

    def one(p):
        t = time.time()
        text = ask(a.model, prompt, p.read_bytes())
        return p.stem, {"answer": parse(text), "raw": text, "seconds": round(time.time() - t, 1)}

    todo = [a.pics / f"{i:02d}-{k}.png" for k in a.kinds.split(",") for i in range(1, a.limit + 1)]
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        res = dict(ex.map(one, todo))
    a.out.write_text(json.dumps({"model": a.model, "prompt": prompt, "results": res}, indent=1))
