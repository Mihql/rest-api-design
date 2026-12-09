# Explain the difference between GET, POST, PUT, PATCH, and DELETE.
GET, POST, PUT, PATCH and DELETE are the five core HTTP methods used in web development and APIs to read, create, and remove data on a server.

Method | CURD Action |        Purpose           | Request Body? | Safe? | Idempotent?
---------------------------------------------------------------------------------------
GET     Read            Fecthes existing data       No              Yes     Yes
                        without changing it.

POST    Create          Creates a brand-new         Yes             No      No
                        resource.

PUT     Update (Full)   Replaces an entire
                        existing resource.          Yes             No      Yes

PATCH   Update (Partial) Modifies only specific
                         fields of a resource.      Yes             No      Sometimes*

DELETE  Delete          Removes a specific          Optional        No      Yes
                        resource.           


*Note: Whether PATCH is idempotent depends on how the server handles the specific update instructions.


GET (Retrives data). Fetches information from a server without altering anything. When you load a webpage or view user profile, your browser sends a GET request. Because it only reads data, it does not carry a request body: any filters or search terms go directly into the URL.

POST (Create new data). Submits new data to a server to create a brand-new resource. Examples inludes submittig a signu form or publishing a new social media post. The server processes the data in the request body and assigns the new item a unique ID.

PUT (Replace existing data). Overwrites an entire existing resource with a brand-new version. Even if you only want to change one detail-like a user's email address-you muust send the entire user profile in the request body. Any fields you leave out may be erased or reset to null. (IF tthe resource dosen't exits yet, PUT can sometimes create it.)

PATCH (Partially update data). Instructs the server to delete a specific resource indentified by its URL (for exampple, DELETE /users/42).

DELETE (Remove data). Instructs the server to delete a specific resource indentified by it's URL (for example, DELETE /User/42).


## Key Techincal Concepts
Understanding two core rules---Saftey and Idempotency---explains why developers choose one method over another:

* Safe Methods: A method is "safe" if it does not alter the state of the server. GET is the only safe method in this groud because it strictly reads data. Browsers can safetly preload or cache GET requests without worring about accidentally buying an item or deleting a file.

* Idempotent Methods. A method is "idempotent" if making tthe exact sane request multiple times produces the exact sane outcome on the server as making it once. As detailed in the Postman Blog, GET, PUT, and DELETE are always idempotent:
### Calling GET 10 times returns the same data.
### Calling PUT 10 times with the same profile data leaves the profile in that exact state.
### Calling DELETE 10 times 0n /user/42 leaves user 42 deleted (even if calls 2 through 10 returns a 404 Not Found error).
### POST is not idenpotent. If a user clicks "Submit Order" twice due to a slow connection, two separate POST requests will create two separate orders.


# Explain suitable HTTP status codes for common API operations.
HTTP status codes are three-digit numbers returened by a server to tell the client whether an API request succeeded, failed due to cleint input, or hit a server error.

Rather than retruning 200 ok for every reponse and hiding error details inside a json body, well-designed APIs use standard status codes so client applications can react automatically.

## 1. Success Codes (2xx) by Operation
Different CRUD operations call for specific 2xx codes depending on whjether a resource was created, modified, or deleted:

Operations  |   Primary Code    |   Alternative Code(s) |   When to use
---------------------------------------------------------------------------------------------------------------
GET (Read)      200 OK              206 Partial             Returns the requested data in the response body.
                                    Content                 (For empty search lists, still retrun 200 with an empty array [].)

POST (Create)   201 Created         202 Accepted            Confirms a new resource was created. Usually includes a Location header
                                                            pointing to the new item's URL.

PUT/PATCH       200 OK              204 No Content          Use 200 if returing the updated object in the response body; use 204   if                                                          updating silently with no body.

DELETE (Remove) 204 No Content      200 OK                  204 is the standard when deletion succeeds and no response body is                                                          needed.

* 202 Accepted (Asynchronous tasks). Used for POST, PUT, or DELETE requests that trigger long-running background jobn (like generating a video or processing a bulk upload). It tells the client, "We received your request and queued it, though it isn;t finished yet."

## Client Error Codes (4xx)
A 4xx code signals that the caller sent invalid data, lacks permission, or requested something that doesn't exist:

* 400 Bad Request. The server cannot parse the rquest due to malformed syntax, invalid JSON formatting, or missing required headers.

* 401 Unautorized VS. 403 Forbidden. Although named "Unauthorized," 401 actually means unauthenticated--the cleint didn't provide valid login credentials or an API toekn. 403 means the server knows who the user is, butthier account role or plan lacks permissin to access that specific resource.

* 404 Not Found. The requested endpoint URL or specific resource ID (such as /user/999) does not exit.

* 405 Method Not Allowed. The endpoint exits, but it doesn't support the HTTP method used (for example, sending a DELETE request to a read-only /reports endpoint).

* 409 Conflict. The request is valid, but it clashes with the current state of the server--such as tring to register an email address that is already taken, or editing an outdated version of a record.

* 422 Unprocessable Content (Unprocessable Entity). The JSON syntax is valid (unlike a 400), but the data fails business or validation rules--for instance, entering a birthdate in the future or a password that is too short.

* 429 Too Manyb Requests. The client exceeded the API's reate limit. Resonses often include a Retry-After header indicating how many seconds to wait.

## Server Error Codes (5xx)
A 5xx code means the client's request was valid, but something broke on the backend. Unlike 4xx errors, clients can usally retry these requests safely:

* 500 Internal Server Error. A generic catch-all indicating an unhandled exception, database crash, or bug in the server code.

* 502 Bad Gateway. Your API server acts as a middleman (gateway/proxy) and received and invalid response from an upstream service or thrid-party API.

* 504 Gateway Timeout. An upstream service or database took too long to respond to your server.


# Explain idempotency and why it matters.
Idempotebcy means that making the exact same API request multiple times produces the exact same final state on the server as making it just once.

Whether a client sends the reqest 1 time or 100 times, any call after the first successful one causes no extra side effects.

(Note: Idempotency refers to the server's state, not the HTTP status code retured. For example, calling DELETE /users/42 twice might return 204 No Content the first time and 404 Not Found the second time--the status codes differ, but the server state is identical becuase user 42 is deleted.)

## Why Idempotency Matters
Networks are unreliable. WHen a client sends a request and the connection drops or times out before a response arrives, the client has no way of knowing if the sever proceswsed the requests or never recieved it.

Idempotency solves this uncertainty in three major ways:

* Prvents duplicate actions and double charges. In payment or e-commerce systens, a user might diuble-click "Pay" on a freezing screen, or a mobile app might automatically retry a timed-out request. Without idempotency, the customer gets charged twice or receives two identical orders.

* Enables safe automatic retries. Modern distributed systems and API clients rely on automatic retry logic (often with exponential backoff) to recover from temporary network blips or 503 Service Unavaialble errors. Knowing an endpoint is idempotent lets developers safely retry failedn calls without risking data corruption.

* Maintains data consistency. When background workers, wenhooks, or message queuesb delivers the same event more than once ("at-least-once delivery"), idempotent endpoints ensure database records don't get duplicated or knocked out of sync.

## How to Acheive Idempotency in Practice

### Different HTTP Methods handle idempotency differently:

* (GET, PUT, DELETE). These methdos are idempotent by design when implemented properly. Fetching a record (GET), overwritting a record with a full payload (PUT), or deleting a specific ID (DELETE) leaves the database in the exact same state on repeact calls.

* Making Non-Idempotent Methods (POST, PATCH) Idempotent. Because POST creates a new resource every time it is called, it is not naturally idempotent. As outlined in the Google Cloud Idempotency Guide, developers solve this using an Idempotency Key:

1. Client generates a key. Before sending a POST request (like creating a payment), the client generates a unique ID (Usally a UUID) and sends it in a header, such as Idempotency-Key: 9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d.

2. Server checks the key. When the server receives the request, it checks a fast cache (like Redis) or database table to see if it has already processed that key. 

3. Server replays or processes. If the key is new, the server runs the transaction, saves the key alongside the result, and responds. If the key already exists (because the client retried), the server skips running the payment again and immediately returns the saved response from the first attempt.


# Design REST endpoints for a task-management application.
A clean REST API for a task-management app uses plural noun endpoints (/pojects, /tasks, /comments), standard HTTP methods, and clear status codes to manage work items.

Below is a production-ready REST API design covering core resources, nested relationships, filtering, and edge-casing handling.

1. Core Resouces & Endpoints

Projects (/projects)

Projects act as top-level container for grouping related tasks.

Methods |           Endpoint                |           Purpose                                 |   Success Code    | Idempotent?
-----------------------------------------------------------------------------------------------------------------------------------
GET         /api/v1/projects                    List all projects the user can access.               200 OK              Yes

POST        /api/v1/projects                    Create a new project.                                201 Created         NO

GET         /api/v1/projects/{projectId}        Retrieve details for a single project.               200 OK              Yes

PATCH       /api/v1/projects/{projectId}        Update project name, description, or                 200 OK              Usually*
                                                archive status.                     

DELETE      /api/v1/projects/{projectID}        Delete a project (and optionally cascasde-           204 No Content      Yes
                                                delete tasks).

Tasks (/tasks)

Tasks can be accessed both nested under a project (for creation and project-scoped views) and directly by their unique ID (for fast updates and global views like "My Tasks").

Methods |           Endpoint                    |           Purpose                                 |   Success Code    | Idempotent?
-------------------------------------------------------------------------------------------------------------------------------------
GET         /api/v1/projects/{projectId}/tasks      List all tasks inside a specific project.           200 OK              Yes

POST        /api/v1/projects/{projectId}/tasks      Create a new task inside a project.                 201 Created         NO

GET         /api/v1/tasks                           List tasks across all projects (e.g.,               200 OK              YES 
                                                    "My Assigned Tasks").               

GET         /api/v1/tasks/{taskId}                  Retrieve full details of a single task.             200 OK              YES

PUT         /api/v1/tasks/(taskId)                  Replace the entire task object with a new version   200 OK              YES

PATCH       /api/v1/tasks/{taskId}                  Partially update fields (eg., status, assigneeId,   200 OK              Usually* 
                                                    dueDate).

DELETE      /api/v1/tasks/{tasksId}                 Permanently remove a task                           204 No Content      Yes

Task Comments (/comments)

Comments stay strictly nested under tasks because they have no standalone meaning withouy a parent task.

Methods |           Endpoint                    |           Purpose                                 |   Success Code    | Idempotent?
-------------------------------------------------------------------------------------------------------------------------------------
GET         /api/v1/tasks/{taskId}/comments         List all comments on a task (chronological order)   200 OK              Yes

POST        /api/v1/tasks/{taskId}/comments         Add a new comment to a task.                        201 Created         No

PATCH       /api/v1/comments/{commentId}            Edit the text of an existing comment.               200 OK              Yes

DELETE      /api/v1/comments/{commentId}            Delete a comment.                                   204 No Content      Yes

2. Query Parameters for Filtering, Sorting & Pagination
Instead of creating custom endpoints like /tasks/completed or /tasks/overdue, use query parameters on GET collection endpoints:

* Filtering: GET /api/v1/tasks?status=in_progress&priority=high&assigneeID=usr_89
* Date Ranges: GET /api/v1/tasks?dueBefire=2026-12-31T23:59:59Z
* Search: GET /api/v1/tasks?sort=-priority,dueDate (prefix - indicates descending order)
* Paginaton: GET /api/v1/tasks?limt=20&cursor=euJpZCI6MT... (cursor-based pagination prevents skipped or duplicate items when tasks are added/moved in real time)

3. Sample Request & Response Payloads
Creating a Task (POST /api/v1/projects/proj_101/tasks)

Request Headers:

http

Content-Type: appllication/json
Authorization: Bearer <token>
Idempotency-key: 550e8400-329b-41d4-a716-446655440000

Request Body:

json

{
    "title": "Design database schema",
    "description": "Include indexex for user_id and due_date",
    "status": "todo",
    "priority": "high",
    "assigneeId": "usr_42",
    "dueDate": "2026-12-15T17:00;00Z",
    "tags": ["backend", "database"]
}

Response (201 Created + Header Location: /api/v1/tasks/tsk_789):

json

{
    "id": "tsk_789",
    "projectId": "proj_101",
    "title": "Design database schema",
    "description": "Include indexes for user_id and due_date",
    "status": "todo",
    "priority": "high",
    "assignee": {
        "id": "usr_42",
        "name: "Amina Patel"
    },
    "dueDate": "2026-12-15T17:00:00Z",
    "tags": ["backend", "database"],
    "createdAt": "2026-12-08T11:01:00Z"
}

Updating Task Status (PATCH /api/v1/tasks/tsk_789)

Avoid action-based URL like POST /taks/tsk_789/complete. Instead, treat state changes as partial updates to the resource's fields:

json
{
    "status": "done"
}

Returns 200 OK with the updated task object.

4. Key Architectural Design Choices
* Avoid Deep Nesting. Never build URLs deeper than two levels (e.g., avoid /projects/101/tasks/789/comments/55). Once a task or comment is created, it has a globally unique ID (tsk_789, cmt_55), so direct top-level routes like PATCH/tasks/789 keep URLs clean and simplify authorization checks.

* Safe Retries on Creation. Supporting on optional Idempotency-key header on POST /projects/{projectId}/tasks ensure a flaky mobile connection wont create duplicate task if the client retires.

* Consistent Error Handling. Return 404 Not Found if a project or task doesn't exits (or if the user lacks permission to see it, preventing data leak), 409 Conflict if two users edit a task simultaneoysly using optimistic locking (If-status isn't one of todo, in_progress, or done.)


# Define pagination, filtering, and sorting conventions.

Standardizing pagination, filtering, and sorting via URL query parameters keeps colection endpoints (GET /tasks, GET /projects) predictable, fast, and easy to cache.

Below is a clean, production-grade convention set designed for REST APIs, including exact query syntax, JSON response envelopes, and edge-case rules.

1. Pagination Conventions
Large datasets must never be returned in a single unbounded response. Depending on your UI and database needs, choose Cursor-Based (recommended for dynamic feeds/task lists) or Offset-Based pagination.

Feature                             |       Cursor-Based (Recommended)                                      |       Offset_Based
-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
Query Syntax                            ?limit=20&curosr=eyJpZCI6MT...                                          ?page=2&limit=20 (or offset=20&limit=20)

How it works                            Uses an opaque, Base64-encoded pointer (cursor)                                                              
                                        making the exact posistion of the last item seen.                       Skips N rows in the database (OFFSET 20 LIMIT 20).

Pros                                    No skipped for duplicate items when tasks are                           Allows users to jump directly to "Page 14" and easily displays total
                                        added/deleted in real time; fast 0(1) index lookups                     page counts.
                                        on huge tables.                                                                    
                                        
Cons                                    Cannot jump to arbitrary page numbers directly.                         Slows down sigificantly on deep pages; shifts items if new rows are inserted
                                                                                                                mid-browse.

Standard Rules
* Enforce strict limits: Default to limit=20 and cap requests at max_limits=100. If a client requests limit=5000, either clamp it to 100 or return 400 Bad Request.

* Consistent response envelope: wrap paginated lists in a predictable metadata object so client don't have to parse custom HTTP Link headers unless they want to:

json

{
    "data": [
        {"id": "tsk_789", "title": "Design database schema"}
    ],
    "pagination": {
        "limit" 20,
        "nextCursor": "eyJjcmVhdGVkQXQiOiIyMDI2LTEyLTA4VDEyOjAwOjAwWiIsImlkIjoidHNrXzc4OSJ9"
        "previousCursor": null,
        "hasMore": true
    }
}

2. Filtering Conventions

Pass filters as explict key=value query parameters on collection endpoints rather than creating separate routes.

Standard Filter Patterns

* Exact Match: GET /task?status=in_progress&assigneeId=usr_42
    Multiple parameters combine with logical AND.

* Multi-Value (IN clause): Use comma-separated values for OR matching within a single field:
    GET /task?status

• 
	• GET /tasks?status=todo,in_progress (matches tasks that are either todo OR in_progress)
• Comparison Operators (Ranges): Append bracketed suffixes ([gte], [lte], [gt], [lt]) for dates and numbers:
	• GET /tasks?dueDate[gte]=2026-12-01T00:00:00Z&dueDate[lte]=2026-12-31T23:59:59Z
	• GET /tasks?storyPoints[gt]=3
• Null / Empty Checks: Support explicit null keywords:
	• GET /tasks?assigneeId=null (returns unassigned tasks)
• Full-Text Search: Reserve q (or search) for keyword searches across text fields like title and description:
	• GET /tasks?q=authentication

Filter Validation Rules

• Whitelist allowed fields: Never blindly pass raw query parameters to database queries. Only allow filtering on indexed, safe fields (status, priority, assigneeId, dueDate).
• Unknown or invalid parameters: Return 400 Bad Request with a clear error message if a client filters by a forbidden field (e.g., ?passwordHash=...) or passes an invalid enum value (?status=banana).
• Empty matches: If a valid filter matches zero records, return 200 OK with "data": []—never 404 Not Found.

3. Sorting Conventions

Use a single sort parameter accepting a comma-separated list of field names.

Standard Sort Syntax

• Ascending order (default): GET /tasks?sort=dueDate
• Descending order (prefix with -): GET /tasks?sort=-createdAt
• Multi-field sorting: GET /tasks?sort=-priority,dueDate
	• Sorts by priority descending first, then breaks ties using dueDate ascending.

Sorting Edge-Case Rules

• Deterministic tie-breaking: Always append a unique, immutable tie-breaker field (like id or createdAt) internally on the backend (e.g., ORDER BY due_date ASC, id ASC). Without a tie-breaker, records with identical dueDate values can shuffle randomly across pages, breaking cursor pagination.
• Null placement: Explicitly define whether NULL values (like tasks without a dueDate) appear first or last (NULLS LAST is standard for ascending due dates so tasks with actual deadlines appear at the top).
• Indexed fields only: Restrict sorting to database-indexed columns (createdAt, updatedAt, dueDate, priority) to prevent full-table scans, returning 400 Bad Request for unindexed fields.

Putting It All Together (Full Example)

A real-world request combining filtering, sorting, and cursor pagination:
http
GET /api/v1/projects/proj_101/tasks?status=todo,in_progress&priority=high&dueDate[lte]=2026-12-20T00:00:00Z&sort=-priority,dueDate&limit=25&cursor=eyJpZCI6InRza18xMDIifQ==
Use code with caution.
• Scope: Tasks in project proj_101
• Filter: Status is todo OR in_progress, priority is high, and due on or before Dec 20, 2026
• Sort: Highest priority first, then earliest due date
• Paginate: Return 25 items starting after cursor eyJpZCI6InRza18xMDIifQ==

