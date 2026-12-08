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



