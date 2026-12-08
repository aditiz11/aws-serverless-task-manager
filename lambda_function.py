
import json
import os
import uuid
import boto3
from botocore.exceptions import ClientError

# Initialize DynamoDB resource
dynamodb = boto3.resource(
    "dynamodb",
    region_name=os.environ.get("AWS_DEFAULT_REGION", "ap-south-1")
)

TABLE_NAME = os.environ.get("TABLE_NAME", "Tasks")


def get_table():
    """Return the DynamoDB table."""
    return dynamodb.Table(TABLE_NAME)


def response(status_code, body):
    """Create a standard API Gateway response."""
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(body)
    }


def lambda_handler(event, context):
    """Handle API Gateway requests."""

    try:
        method = event.get("requestContext", {}).get(
            "http", {}
        ).get("method")

        path_parameters = event.get("pathParameters") or {}
        task_id = path_parameters.get("id")

        table = get_table()

        # GET /tasks - List all tasks
        if method == "GET" and not task_id:
            result = table.scan()
            return response(200, result.get("Items", []))

        # GET /tasks/{id} - Get one task
        elif method == "GET" and task_id:
            result = table.get_item(
                Key={"id": task_id}
            )

            task = result.get("Item")

            if not task:
                return response(404, {"error": "Task not found"})

            return response(200, task)

        # POST /tasks - Create a task
        elif method == "POST":
            body = json.loads(event.get("body") or "{}")

            title = body.get("title")

            if not title or not isinstance(title, str) or not title.strip():
                return response(400, {"error": "Title is required"})

            task = {
                "id": str(uuid.uuid4()),
                "title": title.strip(),
                "completed": False
            }

            table.put_item(Item=task)

            return response(201, task)

        # PUT /tasks/{id} - Update a task
        elif method == "PUT" and task_id:
            body = json.loads(event.get("body") or "{}")

            if not body:
                return response(400, {"error": "Update data is required"})

            update_fields = []
            expression_values = {}
            expression_names = {}

            if "title" in body:
                if not isinstance(body["title"], str) or not body["title"].strip():
                    return response(400, {"error": "Title cannot be empty"})

                update_fields.append("#title = :title")
                expression_names["#title"] = "title"
                expression_values[":title"] = body["title"].strip()

            if "completed" in body:
                if not isinstance(body["completed"], bool):
                    return response(400, {"error": "Completed must be a boolean"})

                update_fields.append("#completed = :completed")
                expression_names["#completed"] = "completed"
                expression_values[":completed"] = body["completed"]

            if not update_fields:
                return response(400, {"error": "No valid fields to update"})

            result = table.update_item(
                Key={"id": task_id},
                UpdateExpression="SET " + ", ".join(update_fields),
                ExpressionAttributeNames=expression_names,
                ExpressionAttributeValues=expression_values,
                ConditionExpression="attribute_exists(id)",
                ReturnValues="ALL_NEW"
            )

            return response(200, result.get("Attributes", {}))

        # DELETE /tasks/{id} - Delete a task
        elif method == "DELETE" and task_id:
            result = table.delete_item(
                Key={"id": task_id},
                ConditionExpression="attribute_exists(id)",
                ReturnValues="ALL_OLD"
            )

            deleted_task = result.get("Attributes")

            if not deleted_task:
                return response(404, {"error": "Task not found"})

            return response(200, {"message": "Task deleted"})

        # Unsupported route
        return response(400, {"error": "Invalid request"})

    except json.JSONDecodeError:
        return response(400, {"error": "Invalid JSON"})

    except ClientError as error:
        error_code = error.response.get("Error", {}).get("Code")

        if error_code == "ConditionalCheckFailedException":
            return response(404, {"error": "Task not found"})

        print(f"DynamoDB error: {error}")
        return response(500, {"error": "Database operation failed"})

    except Exception as error:
        print(f"Unexpected error: {error}")
        return response(500, {"error": "Internal server error"})
