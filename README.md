# Serverless Task Manager | AWS

A serverless REST API for managing tasks, built using **AWS Lambda, Amazon API Gateway, and Amazon DynamoDB**. The application supports creating, retrieving, updating, and deleting tasks through HTTP endpoints.

The project was implemented locally, deployed and tested on AWS, and its AWS resources were deleted after successful testing to avoid leaving unnecessary resources running.

## Architecture

```mermaid
flowchart TD
    A[Client / HTTP Request] --> B[Amazon API Gateway]
    B --> C[AWS Lambda - Python 3.13]
    C --> D[Amazon DynamoDB]
    D --> C
    C --> B
    B --> A
```
## Screenshots

### 1. Automated Unit Tests

All 15 automated tests passed: 7 local application tests and 8 Lambda handler tests.

![Automated Tests](screenshots/test_lambda_function-testing.png)

### 2. DynamoDB Table

Configuration of the `Tasks` table, including its partition key and capacity settings.

![DynamoDB Table](screenshots/dynamodb-table.png)

### 3. IAM Role and Permissions

Dedicated Lambda execution role with restricted DynamoDB permissions.

![IAM Role](screenshots/iam-role-permissions-policy.png)

![IAM PERMISSION](screenshots/iam-role-permissions.png)

### 4. AWS Lambda Function

Lambda function configuration, Python runtime, and deployment settings.

![Lambda Function](screenshots/lambda-function-creation.png)
![Lambda Function Deployment](screenshots/lambda-deploymnent.png)

### 5. API Gateway Overview

HTTP API configuration and Lambda integration.

![API Overview](screenshots/api-gateway-overview.png)

### 6. API Gateway Routes

All five CRUD routes configured and connected to the Lambda function.

![API Routes](screenshots/api-gateway-routes.png)

### 7. API Gateway Stage

The `$default` stage with automatic deployment enabled.

![API Stage](screenshots/api-gateway-stage.png)

## 8. Live AWS API Testing

The deployed REST API was tested using PowerShell and the Amazon API Gateway Invoke URL. All five CRUD operations were successfully verified.

### Initial API Response and Task Creation

The API initially returned an empty task list. A new task was then created successfully using the POST endpoint.

![Initial API Response and Task Creation](screenshots/output-post-nd-get.png)

### Retrieve and Update Task

The GET endpoint retrieved the task by ID, and the PUT endpoint successfully updated its title and completion status.

![Retrieve and Update Task](screenshots/output-put-nd-delete.png)

### Delete Task and Verify Removal

The DELETE endpoint successfully removed the task. A final GET request confirmed that the task list was empty.

![Delete Task and Verify Removal](screenshots/output-table-intialize.png)

### AWS Services Used

| Service | Purpose |
|---|---|
| Amazon API Gateway (HTTP API) | Exposes REST API endpoints |
| AWS Lambda | Executes the Python backend |
| Amazon DynamoDB | Stores task records |
| AWS IAM | Controls Lambda access to DynamoDB |

**AWS Region:** Asia Pacific (Mumbai) — `ap-south-1`

## Features

- Create a new task.
- Retrieve all tasks.
- Retrieve a task by its ID.
- Update a task's title and completion status.
- Delete a task.
- Validate incoming JSON requests.
- Handle invalid requests and tasks that do not exist.
- Use environment variables to configure the DynamoDB table.
- Apply least-privilege IAM permissions for database access.

## Technology Stack

- Python 3.13
- AWS Lambda
- Amazon API Gateway (HTTP API)
- Amazon DynamoDB
- AWS IAM
- Boto3
- Python `unittest`
- PowerShell for API testing

## Project Structure

```text
aws-serverless-task-manager/
│
├── app.py
├── lambda_function.py
├── test_app.py
├── test_lambda_function.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── screenshots/
    ├── automated-tests.png
    ├── dynamodb-table.png
    ├── iam-role.png
    ├── lambda-function.png
    ├── api-overview.png
    ├── api-routes.png
    └── api-stage.png
```

The local application uses an in-memory data store for development and testing. The AWS Lambda implementation uses DynamoDB for persistent task storage.

## API Endpoints

All endpoints were configured through Amazon API Gateway and integrated with the same Lambda function.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/tasks` | Retrieve all tasks |
| POST | `/tasks` | Create a new task |
| GET | `/tasks/{id}` | Retrieve a task by ID |
| PUT | `/tasks/{id}` | Update an existing task |
| DELETE | `/tasks/{id}` | Delete a task |

### Example Requests and Responses

**1. Create a task**

`POST /tasks`

Request body:

```json
{
  "title": "Learn AWS Lambda"
}
```

Example response:

```json
{
  "id": "generated-task-id",
  "title": "Learn AWS Lambda",
  "completed": false
}
```

**2. Retrieve all tasks**

`GET /tasks`

Returns an array containing the available tasks.

**3. Retrieve a task by ID**

`GET /tasks/{id}`

Returns the task matching the supplied ID.

**4. Update a task**

`PUT /tasks/{id}`

Request body:

```json
{
  "title": "Learn AWS Lambda and DynamoDB",
  "completed": true
}
```

The endpoint supports updating the task title and completion status.

**5. Delete a task**

`DELETE /tasks/{id}`

Deletes the task matching the supplied ID.

## Database Design

**DynamoDB table:** `Tasks`

| Attribute | Type | Description |
|---|---|---|
| `id` | String (Partition Key) | Unique identifier for each task |
| `title` | String | Task description |
| `completed` | Boolean | Task completion status |

The table uses the DynamoDB Standard table class and provisioned capacity during the demonstration deployment.

## IAM Permissions

A dedicated IAM execution role was created for the Lambda function.

The custom policy followed the principle of least privilege by restricting DynamoDB access to the `Tasks` table and allowing only the required actions:

- `dynamodb:Scan`
- `dynamodb:GetItem`
- `dynamodb:PutItem`
- `dynamodb:UpdateItem`
- `dynamodb:DeleteItem`

No broad administrative permissions were required.

## Testing

The project includes automated unit tests for both the local application and the Lambda implementation.

### Automated Tests

Run the complete test suite:

```bash
python -m unittest -v
```

The test suite covers:

- 7 local application tests.
- 8 Lambda handler tests using mocked DynamoDB interactions.
- Request validation and CRUD operations.
- Handling of missing tasks and invalid input.

**Result: 15 tests passed.**

### AWS API Testing

The deployed API was tested using PowerShell and the API Gateway Invoke URL.

All five endpoints were successfully tested:

| Operation | Result |
|---|---|
| List tasks | Passed |
| Create task | Passed |
| Get task by ID | Passed |
| Update task | Passed |
| Delete task | Passed |

The created task was also retrieved after creation, updated, deleted, and verified as absent from the final task list.

See the `screenshots/` directory for the test results and AWS configuration evidence.

## Running Locally

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/aws-serverless-task-manager.git
cd aws-serverless-task-manager
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the automated tests:

```bash
python -m unittest -v
```

The local application can also be run independently using:

```bash
python app.py
```

The local application and Lambda handler are separate implementations: the former uses in-memory storage, while the latter integrates with DynamoDB.

## Design Considerations and Limitations

- The local application uses in-memory storage, so its data is not persistent between restarts.
- The Lambda implementation uses DynamoDB for persistent storage.
- The list operation currently uses DynamoDB `Scan` and does not implement pagination. For larger datasets, pagination should be added.
- CloudWatch execution logging was intentionally not enabled for this demonstration.
- No live API endpoint is currently available because the AWS resources were deleted after testing.

## Deployment and Resource Cleanup

The application was deployed and tested in AWS Mumbai (`ap-south-1`) using:

1. An Amazon DynamoDB table.
2. A Python 3.13 AWS Lambda function.
3. A dedicated IAM execution role.
4. An Amazon API Gateway HTTP API with a `$default` stage and automatic deployment.

After verifying all five CRUD operations, the project-specific AWS resources were deleted to avoid leaving unnecessary resources running.

**The repository contains the implementation, automated tests, deployment evidence, and screenshots. A live AWS deployment is not maintained.**

## Future Improvements

- Add DynamoDB pagination for listing tasks.
- Add authentication and authorization.
- Introduce structured logging and monitoring.
- Add integration tests for the deployed API.
- Improve API documentation with an OpenAPI specification.

---

**Project:** Serverless Task Manager  
**Category:** AWS Cloud / Serverless Computing  
**Status:** Implemented, deployed, tested, and documented.