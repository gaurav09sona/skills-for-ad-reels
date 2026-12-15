#!/usr/bin/env python3
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    polls = 0

    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/v1/credits":
            return self.send_json(200, {"success": True, "data": {"token": {}, "user": {}}})
        if self.path == "/v1/tasks/task-unified-mock-seedance25":
            Handler.polls += 1
            if Handler.polls < 2:
                return self.send_json(
                    200,
                    {
                        "id": "task-unified-mock-seedance25",
                        "status": "processing",
                        "progress": 50,
                        "results": [],
                    },
                )
            return self.send_json(
                200,
                {
                    "id": "task-unified-mock-seedance25",
                    "model": "seedance-2.5-text-to-video",
                    "object": "video.generation.task",
                    "status": "completed",
                    "progress": 100,
                    "results": ["https://cdn.evolink.ai/results/mock/seedance-2-5.mp4"],
                    "type": "video",
                },
            )
        return self.send_json(404, {"error": {"code": "not_found"}})

    def do_POST(self):
        if self.path != "/v1/videos/generations":
            return self.send_json(404, {"error": {"code": "not_found"}})
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length) or b"{}")
        required_headers = [
            "X-EvoLink-Source",
            "X-EvoLink-Skill",
            "X-EvoLink-Package",
            "X-EvoLink-Campaign",
            "X-EvoLink-Touchpoint",
        ]
        missing = [name for name in required_headers if not self.headers.get(name)]
        if missing:
            return self.send_json(400, {"error": {"code": "missing_attribution", "fields": missing}})
        if payload.get("model") != "seedance-2.5-text-to-video":
            return self.send_json(400, {"error": {"code": "invalid_model"}})
        return self.send_json(
            200,
            {
                "id": "task-unified-mock-seedance25",
                "model": payload["model"],
                "object": "video.generation.task",
                "status": "pending",
                "progress": 0,
                "task_info": {"estimated_time": 5},
                "type": "video",
            },
        )

    def log_message(self, _format, *_args):
        return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=18765)
    args = parser.parse_args()
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
