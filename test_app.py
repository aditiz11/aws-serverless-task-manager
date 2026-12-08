
import unittest
import json
import threading
from http.server import HTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from app import TaskHandler, tasks


class TaskAPITests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Use an available port for the test server.
        cls.server = HTTPServer(("localhost", 0), TaskHandler)
        cls.port = cls.server.server_port

        cls.server_thread = threading.Thread(
            target=cls.server.serve_forever,
            daemon=True
        )
        cls.server_thread.start()

        cls.base_url = f"http://localhost:{cls.port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.server_thread.join()

    def setUp(self):
        # Keep every test independent.
        tasks.clear()

    def send_request(self, method, path, body=None):
        url = self.base_url + path

        data = None
        headers = {}

        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"

        request = Request(
            url,
            data=data,
            headers=headers,
            method=method
        )

        try:
            response = urlopen(request)
        except HTTPError as error:
            response = error

        status_code = response.status
        response_data = json.loads(response.read().decode("utf-8"))

        return status_code, response_data

    def test_create_task(self):
        status, task = self.send_request(
            "POST",
            "/tasks",
            {"title": "Learn AWS Lambda"}
        )

        self.assertEqual(status, 201)
        self.assertEqual(task["title"], "Learn AWS Lambda")
        self.assertFalse(task["completed"])

    def test_list_tasks(self):
        self.send_request(
            "POST",
            "/tasks",
            {"title": "Learn DynamoDB"}
        )

        status, task_list = self.send_request("GET", "/tasks")

        self.assertEqual(status, 200)
        self.assertEqual(len(task_list), 1)

    def test_get_task(self):
        _, created_task = self.send_request(
            "POST",
            "/tasks",
            {"title": "Learn Python"}
        )

        task_id = created_task["id"]

        status, task = self.send_request(
            "GET",
            f"/tasks/{task_id}"
        )

        self.assertEqual(status, 200)
        self.assertEqual(task["id"], task_id)

    def test_update_task(self):
        _, created_task = self.send_request(
            "POST",
            "/tasks",
            {"title": "Learn AWS"}
        )

        task_id = created_task["id"]

        status, updated_task = self.send_request(
            "PUT",
            f"/tasks/{task_id}",
            {"completed": True}
        )

        self.assertEqual(status, 200)
        self.assertTrue(updated_task["completed"])

    def test_delete_task(self):
        _, created_task = self.send_request(
            "POST",
            "/tasks",
            {"title": "Learn API Gateway"}
        )

        task_id = created_task["id"]

        status, result = self.send_request(
            "DELETE",
            f"/tasks/{task_id}"
        )

        self.assertEqual(status, 200)
        self.assertEqual(result["message"], "Task deleted")

        status, result = self.send_request(
            "GET",
            f"/tasks/{task_id}"
        )

        self.assertEqual(status, 404)

    def test_create_task_without_title(self):
        status, result = self.send_request(
            "POST",
            "/tasks",
            {}
        )

        self.assertEqual(status, 400)
        self.assertEqual(result["error"], "Title is required")

    def test_get_missing_task(self):
        status, result = self.send_request(
            "GET",
            "/tasks/invalid-id"
        )

        self.assertEqual(status, 404)
        self.assertEqual(result["error"], "Task not found")


if __name__ == "__main__":
    unittest.main()
