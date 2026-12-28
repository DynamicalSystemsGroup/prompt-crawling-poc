"""
Not part of the 2024 work. A stand-in for the OpenAI API, for running the crawler without a key or credits.

    uv run exhibit/emulated_openai.py

It answers the prompts in dynamics.py from the canned lists below. They are made up for
testing: they are not model output and not a source of facts about games. It also refuses
requests the real API would refuse: no key, another model, or no strict list format.
"""
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from connectors import LIST_FORMAT, gptConnector

PORT = 8765

# Includes a loop (Dark Souls and Demon's Souls), an apostrophe and a colon
INFLUENCES = {
    "Elden Ring": ["Dark Souls", "Bloodborne", "The Legend of Zelda: Breath of the Wild", "Sekiro"],
    "Dark Souls": ["Demon's Souls", "Ico"],
    "Bloodborne": ["Demon's Souls", "Dark Souls"],
    "Demon's Souls": ["King's Field", "Dark Souls"],
    "The Legend of Zelda: Breath of the Wild": ["The Legend of Zelda"],
}

def canned_names(prompt):
    if match := re.search(r"influenced the creation of (.+?)\? Please", prompt):
        return INFLUENCES.get(match[1], [])
    if "gameplay attributes for the game" in prompt:
        return ["Open World", "Boss Fights", "Player's Choice"]
    if "current platforms for the game" in prompt:
        return ["PlayStation 5", "Personal Computer"]
    raise ValueError(f"no canned reply for: {prompt}")

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(request)
        if self.server.out_of_credits_after is not None and len(self.server.requests) > self.server.out_of_credits_after:
            return self.send(429, {"error": {"message": "You have no credits remaining.", "code": "credit_balance_exhausted"}})
        if len(self.headers.get("Authorization", "")) <= len("Bearer "):
            return self.send(401, {"error": {"message": "Missing API key.", "code": "invalid_api_key"}})
        if self.path != "/v1/chat/completions" or request["model"] != gptConnector.model_identifier:
            return self.send(404, {"error": {"message": "Unknown model or path.", "code": "model_not_found"}})
        if request.get("response_format") != LIST_FORMAT:
            return self.send(400, {"error": {"message": "Expected the strict list format.", "code": "invalid_request"}})

        content = self.server.reply(request["messages"][0]["content"])
        self.send(200, {
            "id": "emulated", "object": "chat.completion", "created": 0, "model": request["model"],
            "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": content}}],
        })

    def send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass

def make_server(port=PORT):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.requests = []
    server.out_of_credits_after = None
    server.reply = lambda prompt: json.dumps({"names": canned_names(prompt)})
    return server

if __name__ == "__main__":
    print(f"Emulated OpenAI API: set OPENAI_BASE_URL=http://127.0.0.1:{PORT}/v1 (Ctrl+C stops it)")
    try:
        make_server().serve_forever()
    except KeyboardInterrupt:
        pass
