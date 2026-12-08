
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import uuid

# Temporary in-memory storage
tasks = {}


class TaskHandler(BaseHTTPRequestHandler):

    def send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def read_body(self):
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            return {}
        return json.loads(self.rfile.read(content_length))

    # GET /tasks or GET /tasks/{id}
    def do_GET(self):
        parts = self.path.strip("/").split("/")

        if self.path == "/tasks":
            self.send_json(200, list(tasks.values()))

        elif len(parts) == 2 and parts[0] == "tasks":
            task = tasks.get(parts[1])

            if task:
                self.send_json(200, task)
            else:
                self.send_json(404, {"error": "Task not found"})

        else:
            self.send_json(404, {"error": "Route not found"})

    # POST /tasks
    def do_POST(self):
        if self.path != "/tasks":
            self.send_json(404, {"error": "Route not found"})
            return

        try:
            body = self.read_body()
        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_json(400, {"error": "Invalid JSON"})
            return

        title = body.get("title")

        if not isinstance(title, str) or not title.strip():
            self.send_json(400, {"error": "Title is required"})
            return

        task_id = str(uuid.uuid4())

        task = {
            "id": task_id,
            "title": title.strip(),
            "completed": False
        }

        tasks[task_id] = task
        self.send_json(201, task)

    # PUT /tasks/{id}
    def do_PUT(self):
        parts = self.path.strip("/").split("/")

        if len(parts) != 2 or parts[0] != "tasks":
            self.send_json(404, {"error": "Route not found"})
            return

        task = tasks.get(parts[1])

        if not task:
            self.send_json(404, {"error": "Task not found"})
            return

        try:
            body = self.read_body()
        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_json(400, {"error": "Invalid JSON"})
            return

        if "title" in body:
            if not isinstance(body["title"], str) or not body["title"].strip():
                self.send_json(400, {"error": "Title cannot be empty"})
                return
            task["title"] = body["title"].strip()

        if "completed" in body:
            if not isinstance(body["completed"], bool):
                self.send_json(400, {"error": "Completed must be true or false"})
                return
            task["completed"] = body["completed"]

        self.send_json(200, task)

    # DELETE /tasks/{id}
    def do_DELETE(self):
        parts = self.path.strip("/").split("/")

        if len(parts) != 2 or parts[0] != "tasks":
            self.send_json(404, {"error": "Route not found"})
            return

        task = tasks.pop(parts[1], None)

        if not task:
            self.send_json(404, {"error": "Task not found"})
            return

        self.send_json(200, {"message": "Task deleted"})


if __name__ == "__main__":
    server = HTTPServer(("localhost", 8000), TaskHandler)
    print("Task Manager API running at http://localhost:8000")
    server.serve_forever()
