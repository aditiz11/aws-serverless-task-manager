
import json
import os
import unittest
from unittest.mock import MagicMock, patch

# Set a local region so boto3 can initialize without AWS configuration.
os.environ.setdefault("AWS_DEFAULT_REGION", "ap-south-1")

import lambda_function


class LambdaTaskTests(unittest.TestCase):

    def setUp(self):
        # Create a fake DynamoDB table for each test.
        self.table = MagicMock()
        self.table_patch = patch.object(
            lambda_function.dynamodb,
            "Table",
            return_value=self.table
        )
        self.table_patch.start()

        os.environ["TABLE_NAME"] = "Tasks"

    def tearDown(self):
        self.table_patch.stop()

    def make_event(self, method, path, body=None, path_parameters=None):
        return {
            "requestContext": {
                "http": {"method": method}
            },
            "rawPath": path,
            "pathParameters": path_parameters,
            "body": json.dumps(body) if body is not None else None
        }

    def get_body(self, result):
        return json.loads(result["body"])

    def test_list_tasks(self):
        self.table.scan.return_value = {
            "Items": [{"id": "1", "title": "Learn AWS", "completed": False}]
        }

        event = self.make_event("GET", "/tasks")
        result = lambda_function.lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 200)
        self.assertEqual(len(self.get_body(result)), 1)
        self.table.scan.assert_called_once()

    def test_get_task(self):
        self.table.get_item.return_value = {
            "Item": {"id": "1", "title": "Learn AWS", "completed": False}
        }

        event = self.make_event(
            "GET", "/tasks/1", path_parameters={"id": "1"}
        )
        result = lambda_function.lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 200)
        self.assertEqual(self.get_body(result)["id"], "1")

    def test_get_missing_task(self):
        self.table.get_item.return_value = {}

        event = self.make_event(
            "GET", "/tasks/1", path_parameters={"id": "1"}
        )
        result = lambda_function.lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 404)

    def test_create_task(self):
        event = self.make_event(
            "POST", "/tasks", {"title": "Learn Python"}
        )
        result = lambda_function.lambda_handler(event, None)

        body = self.get_body(result)

        self.assertEqual(result["statusCode"], 201)
        self.assertEqual(body["title"], "Learn Python")
        self.assertFalse(body["completed"])
        self.assertIn("id", body)
        self.table.put_item.assert_called_once()

    def test_create_task_with_invalid_json(self):
        event = {
            "requestContext": {"http": {"method": "POST"}},
            "rawPath": "/tasks",
            "body": "invalid json"
        }

        result = lambda_function.lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 400)

    def test_update_task(self):
        self.table.update_item.return_value = {
            "Attributes": {
                "id": "1",
                "title": "Learn Python",
                "completed": True
            }
        }

        event = self.make_event(
            "PUT",
            "/tasks/1",
            {"title": "Learn Python", "completed": True},
            {"id": "1"}
        )
        result = lambda_function.lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 200)
        self.assertEqual(self.get_body(result)["title"], "Learn Python")
        self.table.update_item.assert_called_once()

    def test_delete_task(self):
        self.table.delete_item.return_value = {
            "Attributes": {"id": "1", "title": "Learn AWS"}
        }

        event = self.make_event(
            "DELETE", "/tasks/1", path_parameters={"id": "1"}
        )
        result = lambda_function.lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 200)
        self.assertEqual(self.get_body(result)["message"], "Task deleted")
        self.table.delete_item.assert_called_once()

    def test_delete_missing_task(self):
        self.table.delete_item.return_value = {}

        event = self.make_event(
            "DELETE", "/tasks/1", path_parameters={"id": "1"}
        )
        result = lambda_function.lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 404)


if __name__ == "__main__":
    unittest.main()
