# REST API Design — Task Management API

## 1. HTTP Methods

HTTP methods describe the operation a client wants to perform on a resource.

| Method | CRUD action | Purpose | Request body | Safe | Idempotent |
|---|---|---|---|---|---|
| `GET` | Read | Retrieve a resource or collection without changing server state. | Usually no | Yes | Yes |
| `POST` | Create | Create a resource or submit work for processing. | Usually yes | No | No, by default |
| `PUT` | Update (replace) | Replace the complete representation of a resource. | Yes | No | Yes |
| `PATCH` | Update (partial) | Change only the fields specified in the request. | Yes | No | Depends on the patch operation |
| `DELETE` | Delete | Remove a resource. | Usually no | No | Yes |

### Method details

- **GET:** Retrieves data. Filters, search terms, and pagination options are normally sent as URL query parameters.
- **POST:** Submits data to create a resource. The server commonly assigns its ID.
- **PUT:** Replaces the resource representation. Clients should send the complete representation required by the API. A server may support creating a resource with `PUT`, but this API does not need to unless explicitly implemented.
- **PATCH:** Updates selected fields without replacing the entire resource.
- **DELETE:** Requests removal of the resource identified by the URL.

Example partial update:

```http
PATCH /api/v1/tasks/tsk_789
Content-Type: application/json

{
  "status": "done"
}
```

### Safety and idempotency

A **safe** method does not intentionally change server state. `GET` is safe.

An **idempotent** method has the same intended effect on server state whether the same request is made once or multiple times.

- `GET`: repeated requests retrieve data without changing it.
- `PUT`: repeating the same replacement leaves the resource in the same state.
- `DELETE`: repeating the deletion leaves the resource deleted. The response may differ—for example, the first request may return `204` and the next `404`—but the intended server state is unchanged.
- `POST`: generally not idempotent; repeating a create request may create duplicate resources.
- `PATCH`: depends on the operation. Setting `status` to `done` is idempotent; incrementing a balance by 100 is not.

## 2. HTTP Status Codes and Response Standards

The API will use HTTP status codes to communicate the outcome of each request. The following are the planned response conventions for this project.

### 2.1 Success responses (2xx)

| Code | Meaning | Planned API use |
|---|---|---|
| `200 OK` | Request succeeded. | Retrieve resources; return an updated resource; return a collection, including an empty collection. |
| `201 Created` | A resource was created. | Register a user or create a task/project. Include a `Location` header when appropriate. |
| `202 Accepted` | Request accepted for processing; work is not necessarily complete. | Accept a long-running background task, if asynchronous processing is implemented. |
| `204 No Content` | Request succeeded and there is no response body. | Successfully delete a task. |
| `206 Partial Content` | A portion of a resource is returned. | HTTP range requests, such as partial file downloads, if supported. |

Important distinctions:

- `206` is for HTTP range requests, not ordinary API pagination. Paginated collection requests use `200` with pagination metadata.
- `202` confirms acceptance, not successful completion.
- A `204` response must not contain a response body.

### 2.2 Client error responses (4xx)

| Code | Meaning | Planned API use |
|---|---|---|
| `400 Bad Request` | The request is malformed or cannot be parsed. | Malformed JSON or invalid request syntax. |
| `401 Unauthorized` | Authentication is missing or invalid. | Missing, expired, or invalid JWT. |
| `403 Forbidden` | The authenticated user lacks permission. | An authenticated user attempts an operation their permissions do not allow. |
| `404 Not Found` | The requested resource is unavailable. | A task/user does not exist, or a task belongs to another user. |
| `405 Method Not Allowed` | The endpoint does not support the HTTP method. | For example, `DELETE` on a read-only endpoint. |
| `409 Conflict` | The request conflicts with the current resource state. | Duplicate registered email or a conflicting update. |
| `422 Unprocessable Content` | The request can be parsed, but its data fails validation. | Missing required fields, invalid email, invalid data types, or values outside allowed limits. |
| `429 Too Many Requests` | The client exceeded a rate limit. | Requests exceed configured limits. A `Retry-After` header may indicate when to retry. |

### 2.3 Server error responses (5xx)

| Code | Meaning | Example |
|---|---|---|
| `500 Internal Server Error` | An unexpected server-side error occurred. | Unhandled exception or application bug. |
| `502 Bad Gateway` | A gateway or proxy received an invalid response from an upstream service. | An upstream service returned an unusable response. |
| `504 Gateway Timeout` | An upstream service did not respond in time. | A dependent service took too long to respond. |

Clients should not automatically retry every `5xx` request without considering the operation. Retry behavior should account for idempotency and the possibility that a request was processed before the failure occurred.

### 2.4 Validation policy: 400 vs 422

This API distinguishes malformed requests from requests that are syntactically valid but contain invalid data.

| Scenario | Response |
|---|---:|
| Malformed JSON syntax | `400` |
| Missing required task title | `422` |
| Invalid email format | `422` |
| Password below minimum length | `422` |
| Invalid field data type or value | `422` |
| Task title exceeds maximum length | `422` |
| Duplicate email during registration | `409` |
| Missing or invalid JWT | `401` |

FastAPI normally returns `422` for Pydantic request-validation errors. Depending on the parsing failure, malformed JSON may also produce `422` by default. The project will use a custom exception handler to return `400` for malformed JSON while preserving `422` for field-validation failures.

### 2.5 Example response bodies

**201 Created — task created**

```json
{
  "id": 101,
  "title": "Complete Module 3",
  "description": "Finish FastAPI capstone",
  "completed": false
}
```

**202 Accepted — background task accepted**

```json
{
  "task_id": "job_123",
  "status": "processing",
  "message": "Request accepted for processing"
}
```

**204 No Content — task deleted**

No response body.

**400 Bad Request — malformed JSON**

```json
{
  "detail": "Malformed JSON request"
}
```

**422 Unprocessable Content — field validation failure**

```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "Field required",
      "type": "missing"
    }
  ]
}
```

### 2.6 Project response commitments

| Operation or condition | Planned response |
|---|---:|
| Retrieve tasks or user profile | `200` |
| Paginated task collection | `200` |
| Register a user | `201` |
| Create a task | `201` |
| Accept background processing, if implemented | `202` |
| Delete a task successfully | `204` |
| Malformed JSON | `400` |
| Missing/invalid JWT | `401` |
| Authenticated user lacks a general permission | `403` |
| Task/user does not exist | `404` |
| Access another user's task | `404` |
| Duplicate email | `409` |
| Pydantic validation failure | `422` |
| Rate limit exceeded, if implemented | `429` |
| HTTP range download, if implemented | `206` |

These are planned API contracts, not claims that the behavior has already been implemented. Automated endpoint tests must verify them.

## 3. Idempotency

Idempotency means that repeating the same request has the same intended effect on server state as making it once. It concerns the resulting state, not necessarily identical response codes.

For example, deleting `/api/v1/tasks/42` may return `204` the first time and `404` the next time. The task remains deleted in both cases.

### Why it matters

Networks can fail after a server has processed a request but before the client receives the response. The client may retry because it cannot tell whether the original request succeeded.

Idempotency helps to:

- Prevent duplicate actions, such as creating duplicate orders or charging a customer twice.
- Make retries safer after temporary network failures.
- Avoid duplicate or inconsistent records when background workers, webhooks, or message queues deliver the same event more than once.

### Idempotency keys

For operations such as payment or resource creation, the API can support an `Idempotency-Key` header.

1. The client generates a unique key, commonly a UUID.
2. The server checks whether that key has already been processed.
3. If it is new, the server processes the request and stores the result with the key.
4. If the key has already been processed, the server returns the stored result instead of performing the operation again.

Example:

```http
POST /api/v1/projects/proj_101/tasks
Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000
```

The server must define how long keys are retained and how it handles reuse of the same key with a different request body.

## 4. User Ownership and Access Control

The Task Management API will ensure that authenticated users can access and manage only their own tasks.

**Capstone scope:** The required capstone currently uses an in-memory task model. The task representation is:

```json
{
  "id": 101,
  "title": "Complete Module 3",
  "description": "Finish FastAPI capstone",
  "completed": false
}
```

User authentication and ownership are part of the planned API design, but persistent database storage and the SQLAlchemy examples below are not required for the current in-memory capstone implementation.

Every task belongs to exactly one user in the ownership design. Ownership checks must be enforced by the backend, not only by the frontend.

### 4.1 Ownership rules

| Rule | Requirement |
|---|---|
| Task ownership | Every task belongs to exactly one user. |
| Task retrieval | Users can retrieve only their own tasks. |
| Task creation | The authenticated user automatically becomes the task owner. |
| Task updates | Users cannot update another user's task. |
| Task deletion | Users cannot delete another user's task. |
| Authentication | Protected endpoints require valid authentication. |
| Authorization | Ownership is checked before a task is read, updated, or deleted. |

### 4.2 Future extension: database relationship

The following database relationship is an optional future extension. It is not part of the current in-memory capstone implementation.

If the project later moves to persistent database storage, it can use a one-to-many relationship: one user can own many tasks.

**`users` table**

| Column | Purpose |
|---|---|
| `id` | Primary key |
| `username` | User's name |
| `email` | User's email address |
| `hashed_password` | Stored password hash |

**`tasks` table**

| Column | Purpose |
|---|---|
| `id` | Primary key |
| `title` | Task title |
| `description` | Optional task description |
| `completed` | Completion state |
| `user_id` | Foreign key referencing `users.id` |

The `user_id` foreign key establishes task ownership.

### 4.3 Authorization behavior

Assume User A has `user_id = 1` and User B has `user_id = 2`. User A creates task `101`, so its `user_id` is `1`.

| Request | Expected response |
|---|---:|
| User A retrieves task 101 | `200` |
| User B retrieves task 101 | `404` |
| User A updates task 101 | `200` |
| User B updates task 101 | `404` |
| User A deletes task 101 | `204` |
| User B deletes task 101 | `404` |
| Unauthenticated user accesses a protected endpoint | `401` |

Authentication is checked before task ownership: unauthenticated requests receive `401 Unauthorized`; authenticated users attempting to access another user's task receive `404 Not Found`.

The API returns `404` for another user's task rather than `403` so it does not reveal whether that private resource exists. This is the project's deliberate resource-hiding policy. A `403` remains appropriate for other authenticated permission failures where revealing the resource is acceptable.

### 4.4 Illustrative database implementation patterns (optional future extension)

The following SQLAlchemy examples illustrate how ownership could be enforced if the project later adopts a database. They are **not the required capstone implementation**.

For the current capstone, use in-memory storage and the core task model shown above. Do not add SQLAlchemy models or database sessions just to complete this version.

If database storage is introduced in a future extension, a task model could associate each task with its owner:

```python
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(String)
    completed = Column(Boolean, default=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
```

A database-backed implementation could retrieve only the current user's tasks:

```python
@app.get("/tasks")
def get_tasks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(Task)
        .filter(Task.user_id == current_user.id)
        .all()
    )
```

A database-backed implementation could verify ownership before updating:

```python
@app.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = (
        db.query(Task)
        .filter(
            Task.id == task_id,
            Task.user_id == current_user.id,
        )
        .first()
    )

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    # Apply the validated update here.
    return task
```

Apply the same ownership filter when deleting a task.

### 4.5 Security requirements

1. Never trust a client-provided `user_id` to establish ownership.
2. Derive the authenticated user from the verified authentication token.
3. Filter task queries using the authenticated user's ID.
4. Verify ownership before updating or deleting a task.
5. Apply authentication consistently to every protected endpoint.
6. Never expose another user's private task data.

**Authentication** answers: “Who are you?”

**Authorization** answers: “What are you allowed to access?”

For this project, JWT authentication establishes identity, while database ownership checks enforce task-level authorization.

## 5. REST Endpoint Design

The current capstone focuses on a single task resource and an in-memory task collection. Use the `/api/v1` prefix and the following **six core task endpoints** as the primary implementation target.

### 5.1 Core capstone endpoints

| Method | Endpoint | Purpose | Success response |
|---|---|---|---:|
| `GET` | `/api/v1/tasks` | Retrieve the task collection. | `200` |
| `POST` | `/api/v1/tasks` | Create a task. | `201` |
| `GET` | `/api/v1/tasks/{task_id}` | Retrieve one task by ID. | `200` |
| `PUT` | `/api/v1/tasks/{task_id}` | Replace the task representation. | `200` |
| `PATCH` | `/api/v1/tasks/{task_id}` | Partially update a task. | `200` |
| `DELETE` | `/api/v1/tasks/{task_id}` | Delete a task. | `204` |

The core task representation is:

```json
{
  "id": 101,
  "title": "Complete Module 3",
  "description": "Finish FastAPI capstone",
  "completed": false
}
```

### 5.2 Core capstone request and response examples

Create a task:

```http
POST /api/v1/tasks
Content-Type: application/json
```

```json
{
  "title": "Complete Module 3",
  "description": "Finish FastAPI capstone",
  "completed": false
}
```

Example success response:

```http
HTTP/1.1 201 Created
Location: /api/v1/tasks/101
```

```json
{
  "id": 101,
  "title": "Complete Module 3",
  "description": "Finish FastAPI capstone",
  "completed": false
}
```

Partially update a task:

```http
PATCH /api/v1/tasks/101
Content-Type: application/json

{
  "completed": true
}
```

Return `200 OK` with the updated task representation.

For `PUT`, send the complete task representation required by the API. For `DELETE`, return `204 No Content` with no response body.

### 5.3 Optional future extensions

The following resources and fields are possible future extensions. They are **not part of the required capstone contract** and should not be added to the current implementation unless the project scope is deliberately expanded.

- **Projects:** Group related tasks under `/api/v1/projects`.
- **Task comments:** Add comments using routes such as `/api/v1/tasks/{task_id}/comments`.
- **Assignees:** Assign tasks to other users.
- **Priorities:** Add values such as `low`, `medium`, and `high`.
- **Tags:** Categorize tasks with labels such as `backend` or `database`.
- **Due dates:** Add a `dueDate` field and date-based filtering.
- **Idempotency keys:** Support an `Idempotency-Key` header for safe retries of resource-creation requests.
- **Persistent database storage:** Replace in-memory storage with a database and SQLAlchemy models.

If these extensions are implemented later, define their request schemas, response behavior, validation rules, and authorization requirements before adding their endpoints.

### 5.4 Endpoint design principles

- Use resource nouns in URLs rather than action names.
- Use the six core task endpoints as the capstone implementation scope.
- Use query parameters for filtering, sorting, and pagination instead of creating many special-purpose routes.
- Check authentication and ownership on every protected resource operation.
- Return consistent error response structures.

## 6. Pagination, Filtering, and Sorting

Collection endpoints such as `GET /api/v1/tasks` must support predictable pagination, filtering, and sorting. Avoid returning an unbounded collection.

### 6.1 Pagination

Two common approaches are cursor-based and offset-based pagination.

| Feature | Cursor-based pagination | Offset-based pagination |
|---|---|---|
| Example | `?limit=20&cursor=<cursor>` | `?page=2&limit=20` |
| How it works | Continues from an opaque pointer to the last item seen. | Skips a specified number of rows. |
| Advantages | Works well with changing datasets and large collections; avoids many duplicate/skip issues caused by inserts between requests. | Easy to understand and supports jumping to a page number. |
| Disadvantages | Cannot directly jump to an arbitrary page number. | Deep offsets can be slower; inserts and deletes can shift page contents. |

**Project convention**

- Use cursor-based pagination for task collections.
- Default `limit` to `20`.
- Set a maximum `limit` of `100`.
- Requests with `limit` greater than `100` return `400 Bad Request`. The server does not silently clamp the value.
- Treat cursors as opaque values generated and interpreted by the server.

Example request:

```http
GET /api/v1/tasks?limit=20&cursor=<opaque_cursor>
```

Example response:

```json
{
  "data": [
    {
      "id": "tsk_789",
      "title": "Design database schema"
    }
  ],
  "pagination": {
    "limit": 20,
    "nextCursor": "<opaque_cursor>",
    "previousCursor": null,
    "hasMore": true
  }
}
```

A valid query that matches no records returns `200 OK` with an empty `data` array.

### 6.2 Filtering

Filtering is an optional capability for the capstone. Start with the core task collection; add filters only when the corresponding task fields and behavior are implemented.

Use explicit query parameters on collection endpoints.

| Pattern | Example | Meaning |
|---|---|---|
| Exact match | `?completed=true` | Tasks marked completed. |
| Text search | `?q=Module` | Search supported text fields such as title and description. |

The following filters require optional future task fields and are not part of the core capstone model: priority, status, due date, story points, and assignee.

Multiple different filter parameters combine with logical AND. Multiple values for one field use OR semantics.

**Filter validation rules**

- Whitelist only filter fields that exist in the implemented task model. For the core model, this may include `completed`. Do not expose filters for optional fields until those fields are implemented.
- Never pass arbitrary client-supplied query parameters directly into database queries.
- Return `400 Bad Request` for unknown or disallowed filter fields and invalid filter syntax or values.
- Return `200 OK` with an empty collection when valid filters match no records.

### 6.3 Sorting

Use a single `sort` query parameter with comma-separated fields.

| Request | Meaning |
|---|---|
| `?sort=dueDate` | Sort by due date ascending. |
| `?sort=-createdAt` | Sort by creation time descending. |
| `?sort=-priority,dueDate` | Sort by priority descending, then due date ascending. |

**Sorting rules**

- Append a unique, stable tie-breaker such as `id` to make ordering deterministic.
- Define where null values appear. For example, due dates may use `NULLS LAST`.
- Allow sorting only on approved fields, preferably fields with suitable database indexes.
- Return `400 Bad Request` for unsupported sort fields or invalid sort syntax.

### 6.4 Combined example

```http
GET /api/v1/projects/proj_101/tasks?status=todo,in_progress&priority=high&dueDate[lte]=2026-12-20T00:00:00Z&sort=-priority,dueDate&limit=25&cursor=<opaque_cursor>
```

This request:

- Selects tasks in project `proj_101`.
- Includes tasks with status `todo` or `in_progress`.
- Includes only high-priority tasks.
- Includes tasks due on or before December 20, 2026.
- Sorts by priority descending, then due date ascending.
- Requests up to 25 tasks after the supplied cursor.

## 7. Implementation Checklist

### Current capstone scope

- [ ] Implement the six core task endpoints using in-memory storage.
- [ ] Keep the task model limited to `id`, `title`, `description`, and `completed`.
- [ ] Do not introduce projects, comments, assignees, priorities, tags, due dates, or SQLAlchemy in the required capstone version.

### API contract and quality

- [ ] Define consistent response schemas.
- [ ] Implement the planned status codes for CRUD endpoints.
- [ ] Configure FastAPI exception handlers.
- [ ] Return `400` for malformed JSON.
- [ ] Preserve `422` for Pydantic field-validation failures.
- [ ] Implement JWT authentication for protected endpoints.
- [ ] Enforce task ownership on retrieval, update, and deletion.
- [ ] Ensure task creation assigns the authenticated user as owner.
- [ ] Define project deletion and task-cascade behavior.
- [ ] Implement pagination, filtering, and sorting validation.
- [ ] Add idempotency-key support where duplicate creation would be harmful.
- [ ] Write pytest tests for success, validation, authentication, authorization, and not-found responses.
- [ ] Verify that `204` responses contain no body.
- [ ] Verify that one user cannot access another user's tasks.

**Engineering principle:** Treat this document as the API contract. Implement and test the behavior consistently rather than choosing response codes independently inside each route handler.
