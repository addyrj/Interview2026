# Fastapi Web Questions Q&A

## Important scenario Q&A

**Q. A FastAPI endpoint changes a database row then returns an invalid response. What does the test need?**

**A.** Exercise the complete boundary with a fixture database. Define transaction timing and response validation, and confirm both stored state and client outcome.

## [Q221. Build CRUD endpoints](../../py-practice/08-fastapi-web-questions/221-build-crud-endpoints.md)

**Q.**

Build Create / Read / Update / Delete endpoints for an `Item` using FastAPI with an in-memory dict. Use proper status codes (201, 204, 404) and response models. Test with `TestClient`.

```python
POST /items   GET /items   GET /items/{id}   PUT /items/{id}   DELETE /items/{id}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from fastapi import FastAPI, HTTPException        # app + error helper
from fastapi.testclient import TestClient         # in-process client (no server)
from pydantic import BaseModel                    # request/response schemas

app = FastAPI()                                   # create app
db: dict[int, dict] = {}                          # in-memory "table"
next_id = 1                                       # auto-increment id


class ItemIn(BaseModel):                          # input schema (no id)
    name: str                                     # required
    price: float                                  # required


class Item(ItemIn):                               # output schema = input + id
    id: int                                       # server-generated


@app.post("/items", response_model=Item, status_code=201)  # Create
def create(item: ItemIn) -> dict:
    global next_id                                # modify counter
    row = {"id": next_id, **item.model_dump()}    # build row
    db[next_id] = row                             # store it
    next_id += 1                                  # bump id
    return row                                    # FastAPI validates against Item


@app.get("/items", response_model=list[Item])     # Read all
def list_items() -> list[dict]:
    return list(db.values())                      # all rows


@app.get("/items/{item_id}", response_model=Item) # Read one
def get_item(item_id: int) -> dict:
    if item_id not in db:                         # missing?
        raise HTTPException(404, "Item not found")  # 404 response
    return db[item_id]                            # found


@app.put("/items/{item_id}", response_model=Item) # Update (replace)
def update(item_id: int, item: ItemIn) -> dict:
    if item_id not in db:                         # missing?
        raise HTTPException(404, "Item not found")  # 404 response
    db[item_id] = {"id": item_id, **item.model_dump()}  # overwrite
    return db[item_id]                            # updated row


@app.delete("/items/{item_id}", status_code=204)  # Delete
def delete(item_id: int) -> None:
    if db.pop(item_id, None) is None:             # nothing to delete?
        raise HTTPException(404, "Item not found")  # 404 response


# ---------- TEST CASES ----------
c = TestClient(app)                               # test client
r = c.post("/items", json={"name": "pen", "price": 2.5})
print(r.status_code, r.json())                    # create
print(c.get("/items/1").json())                   # read one
print(c.put("/items/1", json={"name": "pen", "price": 3}).json())  # update
print(c.get("/items").json())                     # list
print(c.delete("/items/1").status_code)           # delete
print(c.get("/items/1").status_code, c.get("/items/1").json())  # gone

# ============================================
# OUTPUT (real run, Python 3.13):
# ============================================

# 201 {'name': 'pen', 'price': 2.5, 'id': 1}
# {'name': 'pen', 'price': 2.5, 'id': 1}
# {'name': 'pen', 'price': 3.0, 'id': 1}
# [{'name': 'pen', 'price': 3.0, 'id': 1}]
# 204
# 404 {'detail': 'Item not found'}
```

`ItemIn` has no `id`, `Item` adds it, so clients cannot choose ids and responses are filtered by `response_model`. Missing rows raise `HTTPException(404)`. Note: recent Starlette versions print a deprecation warning about `httpx` in `TestClient` (harmless).
हिंदी: ItemIn (id नहीं) और Item (id के साथ) अलग रखो; missing पर 404, create पर 201, delete पर 204।

## [Q222. Dependency injection example](../../py-practice/08-fastapi-web-questions/222-dependency-injection-example.md)

**Q.**

Use FastAPI `Depends` to inject (1) a DB session with setup/teardown and (2) the current user, built on top of the DB dependency. Then override the DB dependency in a test.

```python
def me(user = Depends(current_user)): ...
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from collections.abc import Iterator              # type for yield dependency
from typing import Annotated                      # modern Depends style
from fastapi import Depends, FastAPI, Header, HTTPException  # DI tools
from fastapi.testclient import TestClient         # test client

app = FastAPI()                                   # create app
events: list[str] = []                            # to show dependency lifecycle


class FakeDB:                                     # stand-in for a DB session
    def __init__(self) -> None:
        self.users = {"a1": "Aditya"}             # fake table


def get_db() -> Iterator[FakeDB]:
    events.append("open db")                      # setup (before the endpoint)
    try:
        yield FakeDB()                            # value injected into the endpoint
    finally:
        events.append("close db")                 # teardown (after the response)


DB = Annotated[FakeDB, Depends(get_db)]           # reusable alias


def current_user(db: DB, x_token: Annotated[str, Header()]) -> str:  # dependency with sub-dependency
    name = db.users.get(x_token)                  # look the token up
    if name is None:                              # unknown token
        raise HTTPException(401, "bad token")     # stop here: endpoint never runs
    return name                                   # injected as `user`


@app.get("/me")
def me(user: Annotated[str, Depends(current_user)]) -> dict:
    return {"user": user}                         # no auth code inside the endpoint


# ---------- TEST CASES ----------
c = TestClient(app)                               # normal run
print(c.get("/me", headers={"x-token": "a1"}).json())  # authorised
print(c.get("/me", headers={"x-token": "zz"}).status_code)  # 401
print(events)                                     # db opened/closed for each request


class StubDB(FakeDB):                             # test double
    def __init__(self) -> None:
        self.users = {"t": "Tester"}              # different data


app.dependency_overrides[get_db] = lambda: StubDB()  # swap dependency in tests
print(c.get("/me", headers={"x-token": "t"}).json())  # uses StubDB

# ============================================
# OUTPUT (real run, Python 3.13):
# ============================================

# {'user': 'Aditya'}
# 401
# ['open db', 'close db', 'open db', 'close db']
# {'user': 'Tester'}
```

Dependencies can depend on other dependencies (`current_user` uses `get_db`). The log shows `open db` / `close db` once per request. The 401 is raised inside the dependency, so the endpoint body never runs. `dependency_overrides[get_db]` replaces it with a stub.
हिंदी: Dependency chain बन सकती है; auth fail पर endpoint चलता ही नहीं; test में dependency_overrides।

## [Q223. Pydantic validation example](../../py-practice/08-fastapi-web-questions/223-pydantic-validation-example.md)

**Q.**

Create a `SignUp` model with length/range constraints, a single-field validator, and a cross-field password check. Show the 422 response FastAPI returns for bad input.

```python
@app.post('/signup')
def signup(data: SignUp): ...
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from typing import Annotated                      # Annotated
from fastapi import FastAPI                       # app
from fastapi.testclient import TestClient         # test client
from pydantic import BaseModel, Field, field_validator, model_validator  # validation


class SignUp(BaseModel):
    username: Annotated[str, Field(min_length=3, max_length=12)]  # length rules
    age: Annotated[int, Field(ge=18, le=120)]     # numeric range
    tags: list[str] = Field(default_factory=list, max_length=3)  # at most 3 tags
    password: str                                 # raw password
    confirm: str                                  # must match

    @field_validator("username")                  # check ONE field
    @classmethod
    def no_spaces(cls, v: str) -> str:
        if " " in v:                              # business rule
            raise ValueError("no spaces allowed") # becomes a 422 error
        return v.lower()                          # may also transform the value

    @model_validator(mode="after")                # check fields TOGETHER
    def passwords_match(self) -> "SignUp":
        if self.password != self.confirm:         # cross-field rule
            raise ValueError("passwords do not match")
        return self                               # must return the model


app = FastAPI()                                   # create app


@app.post("/signup")
def signup(data: SignUp) -> dict:
    return {"ok": True, "username": data.username, "age": data.age}  # reached only if valid


# ---------- TEST CASES ----------
c = TestClient(app)                               # test client
good = {"username": "Aditya", "age": "25", "password": "x", "confirm": "x"}  # "25" is coerced to int
print(c.post("/signup", json=good).json())        # valid
bad = {"username": "a b", "age": 10, "tags": list("abcd"), "password": "x", "confirm": "y"}
r = c.post("/signup", json=bad)                   # many errors
print(r.status_code)                              # 422
for e in r.json()["detail"]:                      # one entry per problem
    print(e["loc"], "->", e["msg"])               # where + why
mismatch = {"username": "ok_user", "age": 30, "password": "x", "confirm": "y"}  # only cross-field problem
print(c.post("/signup", json=mismatch).json()["detail"][0]["msg"])  # model_validator runs only if fields are valid

# ============================================
# OUTPUT (real run, Python 3.13):
# ============================================

# {'ok': True, 'username': 'aditya', 'age': 25}
# 422
# ['body', 'username'] -> Value error, no spaces allowed
# ['body', 'age'] -> Input should be greater than or equal to 18
# ['body', 'tags'] -> List should have at most 3 items after validation, not 4
# Value error, passwords do not match
```

Lax mode coerces `"25"` to `25`. All field errors are collected together (`loc` shows where). The `model_validator(mode='after')` runs only if the individual fields passed - that is why the mismatch error is missing in the first bad request.
हिंदी: Fields की सारी errors एक साथ आती हैं; model_validator तभी चलता है जब fields valid हों।

## [Q224. JWT auth example](../../py-practice/08-fastapi-web-questions/224-jwt-auth-example.md)

**Q.**

Implement JWT authentication in FastAPI: `/login` returns a signed token, `/me` requires `Authorization: Bearer <token>`, and expired or tampered tokens give 401. Use PyJWT (`pip install pyjwt`).

```python
curl -H 'Authorization: Bearer <token>' /me
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import hmac                                       # constant-time compare
from datetime import datetime, timedelta, timezone  # token expiry
from typing import Annotated                      # Annotated
import jwt                                        # PyJWT
from fastapi import Depends, FastAPI, HTTPException  # web
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer  # Bearer header parser
from fastapi.testclient import TestClient         # test client
from pydantic import BaseModel                    # login schema

SECRET = "change-me-use-env-var-at-least-32-bytes!"  # signing key (load from env in real apps)
ALGO = "HS256"                                    # HMAC-SHA256
USERS = {"aditya": "pass123"}                     # demo only; real apps store password HASHES

app = FastAPI()                                   # create app
bearer = HTTPBearer()                             # reads "Authorization: Bearer <token>"


class Login(BaseModel):
    username: str                                 # login name
    password: str                                 # login password


def make_token(sub: str, minutes: int = 15) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=minutes)  # expiry time
    return jwt.encode({"sub": sub, "exp": exp}, SECRET, algorithm=ALGO)  # sign payload


def current_user(cred: Annotated[HTTPAuthorizationCredentials, Depends(bearer)]) -> str:
    try:
        payload = jwt.decode(cred.credentials, SECRET, algorithms=[ALGO])  # verify sig + exp
    except jwt.ExpiredSignatureError:             # past `exp`
        raise HTTPException(401, "token expired") # client should re-login
    except jwt.InvalidTokenError:                 # tampered / malformed
        raise HTTPException(401, "invalid token") # reject
    return payload["sub"]                         # username from the token


@app.post("/login")
def login(body: Login) -> dict:
    expected = USERS.get(body.username, "")       # stored password (or empty)
    if not expected or not hmac.compare_digest(expected, body.password):  # timing-safe check
        raise HTTPException(401, "bad credentials")  # same message for both failures
    return {"access_token": make_token(body.username), "token_type": "bearer"}


@app.get("/me")
def me(user: Annotated[str, Depends(current_user)]) -> dict:
    return {"user": user}                         # only reached with a valid token


# ---------- TEST CASES ----------
c = TestClient(app)                               # test client
print(c.post("/login", json={"username": "aditya", "password": "x"}).status_code)  # 401
tok = c.post("/login", json={"username": "aditya", "password": "pass123"}).json()["access_token"]
print(c.get("/me", headers={"Authorization": f"Bearer {tok}"}).json())  # authorised
print(c.get("/me").status_code)                   # no header -> 401 (3.13 / current FastAPI)
old = make_token("aditya", minutes=-1)            # already expired
print(c.get("/me", headers={"Authorization": f"Bearer {old}"}).json())  # expired
print(c.get("/me", headers={"Authorization": f"Bearer {tok}x"}).json()) # tampered

# ============================================
# OUTPUT (real run, Python 3.13):
# ============================================

# 401
# {'user': 'aditya'}
# 401
# {'detail': 'token expired'}
# {'detail': 'invalid token'}
```

`HTTPBearer` extracts the token; `jwt.decode(..., algorithms=[ALGO])` checks signature and `exp`. `compare_digest` avoids timing attacks. The payload is only base64-encoded, NOT encrypted (see alternative), so never put secrets in it. A missing header gives 401 on current FastAPI (older versions returned 403).
हिंदी: Payload encrypt नहीं होता, सिर्फ signed होता है; secret env var में रखो और algorithms हमेशा specify करो।

## [Q225. Custom middleware example](../../py-practice/08-fastapi-web-questions/225-custom-middleware-example.md)

**Q.**

Write a FastAPI middleware that adds `X-Process-Time-Ms` and `X-Request-ID` headers to every response (reuse the client's id if sent). Then show a class-based middleware that blocks a bad `User-Agent`, and the order in which two middlewares run.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import time  # for timing each request
import uuid  # for unique request ids
from fastapi import FastAPI, Request  # app + request type
from fastapi.testclient import TestClient  # in-process HTTP client

app = FastAPI()  # create the app

@app.middleware("http")  # Step 1: register a function middleware
async def add_headers(request: Request, call_next):  # call_next runs the rest of the app
    start = time.perf_counter()  # Step 2: note start time BEFORE the route
    request_id = request.headers.get("x-request-id") or uuid.uuid4().hex[:8]  # reuse or create id
    response = await call_next(request)  # Step 3: run route (and inner middleware)
    elapsed_ms = (time.perf_counter() - start) * 1000  # Step 4: time AFTER the route
    response.headers["X-Process-Time-Ms"] = f"{elapsed_ms:.2f}"  # add timing header
    response.headers["X-Request-ID"] = request_id  # add id header
    return response  # always return the response

@app.get("/ping")  # a simple route
async def ping() -> dict[str, str]:  # return a dict
    return {"msg": "pong"}  # JSON body

# ============================================
# TEST CASES
# ============================================
client = TestClient(app)  # build test client
r = client.get("/ping", headers={"X-Request-ID": "abc123"})  # call with our own id
print(r.status_code, r.json())  # Expected: 200 {'msg': 'pong'}
print(r.headers["x-request-id"])  # Expected: abc123
print("x-process-time-ms" in r.headers)  # Expected: True
print(client.get("/ping").headers["x-request-id"] != "abc123")  # Expected: True (new id generated)
```

`call_next(request)` runs the rest of the app and returns the response, so we can time it and edit headers. A middleware can also return its own response early (short-circuit). The LAST middleware added is the OUTERMOST (runs first).
हिंदी: `call_next` बाकी app चलाता है; बाद में response में headers जोड़ सकते हैं। आख़िरी जोड़ा गया middleware सबसे बाहर होता है।

## [Q226. Background tasks example](../../py-practice/08-fastapi-web-questions/226-background-tasks-example.md)

**Q.**

Build a `/signup` endpoint that returns immediately and sends a welcome email AFTER the response using `BackgroundTasks`. Show that tasks run in the order added and can also be queued from a dependency.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from fastapi import FastAPI, BackgroundTasks  # app + background helper
from fastapi.testclient import TestClient  # in-process client

app = FastAPI()  # create app
log: list[str] = []  # fake "email outbox" to observe side effects

def send_email(to: str, body: str) -> None:  # plain sync function = runs in threadpool
    log.append(f"email to {to}: {body}")  # simulate slow work by recording

@app.post("/signup")  # endpoint
async def signup(email: str, tasks: BackgroundTasks) -> dict[str, str]:  # FastAPI injects tasks
    tasks.add_task(send_email, email, "welcome!")  # Step 1: schedule, do NOT call
    log.append("response being built")  # Step 2: this runs first
    return {"status": "created"}  # Step 3: response goes out, THEN task runs

# ============================================
# TEST CASES
# ============================================
with TestClient(app) as client:  # context manager waits for tasks
    r = client.post("/signup", params={"email": "a@x.com"})  # call endpoint
    print(r.json())  # Expected: {'status': 'created'}
    print(log)  # Expected: ['response being built', 'email to a@x.com: welcome!']
```

`add_task(func, *args)` only registers the call; FastAPI runs it after the response. Sync functions go to a threadpool, `async def` ones run on the event loop. A dependency receives the SAME `BackgroundTasks` object, so tasks from both are merged in order.
हिंदी: `add_task` सिर्फ register करता है, चलाता response के बाद है। Sync function threadpool में चलता है।

## [Q227. WebSocket chat example](../../py-practice/08-fastapi-web-questions/227-websocket-chat-example.md)

**Q.**

Build a tiny WebSocket chat: clients connect to `/ws/{name}`, everyone is told when someone joins, and every message is broadcast to all connected clients. Clean up on disconnect. Test it with `TestClient`.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from fastapi import FastAPI, WebSocket, WebSocketDisconnect  # websocket types
from fastapi.testclient import TestClient  # supports websocket_connect

class Manager:  # keeps track of connected clients
    def __init__(self) -> None:  # init
        self.active: list[WebSocket] = []  # connected sockets

    async def connect(self, ws: WebSocket) -> None:  # on join
        await ws.accept()  # must accept handshake first
        self.active.append(ws)  # remember it

    def disconnect(self, ws: WebSocket) -> None:  # on leave
        self.active.remove(ws)  # forget it

    async def broadcast(self, text: str) -> None:  # send to everyone
        for ws in list(self.active):  # copy list: safe while mutating
            await ws.send_text(text)  # push message

app = FastAPI()  # app
manager = Manager()  # one shared manager

@app.websocket("/ws/{name}")  # websocket route with path param
async def chat(ws: WebSocket, name: str) -> None:  # handler
    await manager.connect(ws)  # join room
    await manager.broadcast(f"{name} joined")  # tell everybody
    try:  # loop until client leaves
        while True:  # keep receiving
            text = await ws.receive_text()  # wait for a message
            await manager.broadcast(f"{name}: {text}")  # fan out
    except WebSocketDisconnect:  # client closed
        manager.disconnect(ws)  # cleanup (important!)

# ============================================
# TEST CASES
# ============================================
client = TestClient(app)  # client
with client.websocket_connect("/ws/ann") as ann:  # ann connects
    print(ann.receive_text())  # Expected: ann joined
    with client.websocket_connect("/ws/bob") as bob:  # bob connects
        print(bob.receive_text())  # Expected: bob joined
        print(ann.receive_text())  # Expected: bob joined (ann also sees it)
        bob.send_text("hi")  # bob speaks
        print(ann.receive_text())  # Expected: bob: hi
        print(bob.receive_text())  # Expected: bob: hi
print(len(manager.active))  # Expected: 0 (all cleaned up)
```

`await ws.accept()` completes the handshake, then `receive_text()` waits for frames inside a loop. When the client leaves, Starlette raises `WebSocketDisconnect` — we catch it and drop the socket so we never write to a dead connection.
हिंदी: Client के जाने पर `WebSocketDisconnect` आता है — उसे पकड़कर socket हटाओ, वरना memory leak होगा।

## [Q228. File upload example](../../py-practice/08-fastapi-web-questions/228-file-upload-example.md)

**Q.**

Create an `/upload` endpoint that accepts a file, rejects wrong content types (415) and files over 1 KB (413), and returns name/size/type. Then show multi-file upload that saves to disk in chunks.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from fastapi import FastAPI, UploadFile, File, HTTPException  # upload types
from fastapi.testclient import TestClient  # client

app = FastAPI()  # app
MAX_BYTES = 1024  # 1 KB limit for demo
ALLOWED = {"text/plain", "image/png"}  # allowed content types

@app.post("/upload")  # endpoint
async def upload(file: UploadFile = File(...)) -> dict[str, object]:  # UploadFile streams from disk/memory
    if file.content_type not in ALLOWED:  # Step 1: validate type
        raise HTTPException(415, "unsupported type")  # 415 Unsupported Media Type
    data = await file.read()  # Step 2: read bytes (async)
    if len(data) > MAX_BYTES:  # Step 3: validate size
        raise HTTPException(413, "too large")  # 413 Payload Too Large
    return {"name": file.filename, "size": len(data), "type": file.content_type}  # metadata

# ============================================
# TEST CASES
# ============================================
client = TestClient(app)  # client
ok = client.post("/upload", files={"file": ("a.txt", b"hello", "text/plain")})  # valid file
print(ok.status_code, ok.json())  # Expected: 200 {'name': 'a.txt', 'size': 5, 'type': 'text/plain'}
bad = client.post("/upload", files={"file": ("a.exe", b"MZ", "application/octet-stream")})  # bad type
print(bad.status_code)  # Expected: 415
big = client.post("/upload", files={"file": ("b.txt", b"x" * 2000, "text/plain")})  # too big
print(big.status_code)  # Expected: 413
print(client.post("/upload").status_code)  # Expected: 422 (file missing)
```

`UploadFile` wraps a spooled temp file; `await file.read()` or chunked reads avoid loading everything at once. Never trust `content_type` or `filename` from the client alone — use `pathlib.Path(name).name` to stop `../` path tricks.
हिंदी: Client का filename/content-type भरोसेमंद नहीं है — `Path(name).name` से path traversal रोको।

## [Q229. Pagination endpoint](../../py-practice/08-fastapi-web-questions/229-pagination-endpoint.md)

**Q.**

Build `GET /items?page=&size=` returning `items, total, page, size, pages`. Validate `page >= 1` and `size` between 1 and 10. Then show cursor (keyset) pagination as an alternative.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Annotated  # for Query metadata
from fastapi import FastAPI, Query  # app + query validation
from fastapi.testclient import TestClient  # client
from pydantic import BaseModel  # response model

app = FastAPI()  # app
DB = [{"id": i, "name": f"item{i}"} for i in range(1, 26)]  # 25 fake rows

class Page(BaseModel):  # response envelope
    items: list[dict]  # rows of this page
    total: int  # total rows overall
    page: int  # current page
    size: int  # page size
    pages: int  # total pages

@app.get("/items", response_model=Page)  # endpoint
async def list_items(
    page: Annotated[int, Query(ge=1)] = 1,  # page >= 1
    size: Annotated[int, Query(ge=1, le=10)] = 5,  # 1..10 per page (cap protects DB)
) -> Page:  # typed return
    total = len(DB)  # count rows
    start = (page - 1) * size  # offset formula
    rows = DB[start:start + size]  # slice = LIMIT/OFFSET
    return Page(items=rows, total=total, page=page, size=size, pages=-(-total // size))  # ceil division

# ============================================
# TEST CASES
# ============================================
client = TestClient(app)  # client
r = client.get("/items", params={"page": 2, "size": 10}).json()  # page 2
print([x["id"] for x in r["items"]], r["total"], r["pages"])  # Expected: [11, 12, 13, 14, 15, 16, 17, 18, 19, 20] 25 3
print(client.get("/items", params={"page": 3, "size": 10}).json()["items"][-1])  # Expected: {'id': 25, 'name': 'item25'}
print(client.get("/items", params={"page": 9}).json()["items"])  # Expected: [] (past the end)
print(client.get("/items", params={"size": 100}).status_code)  # Expected: 422 (size > 10)
```

`Query(ge=1, le=10)` makes FastAPI reject bad values with 422 and caps the page size to protect the DB. Pages are `ceil(total / size)` — written as `-(-total // size)`. Past-the-end pages return an empty list.
हिंदी: `Query(ge=1, le=10)` गलत value पर 422 देता है; max size लगाना ज़रूरी है।

## [Q230. Rate limiting endpoint](../../py-practice/08-fastapi-web-questions/230-rate-limiting-endpoint.md)

**Q.**

Add rate limiting (3 requests per 10 seconds per client IP) to a FastAPI route using a dependency. Return `429` with a `Retry-After` header when exceeded. Make the clock injectable so tests are deterministic. Show a fixed-window alternative.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import math, time  # ceil + clock
from collections import defaultdict, deque  # per-client storage
from fastapi import FastAPI, Depends, HTTPException, Request  # web
from fastapi.testclient import TestClient  # client

class SlidingWindowLimiter:  # callable dependency
    def __init__(self, limit: int, window: float, clock=time.monotonic) -> None:  # config
        self.limit, self.window, self.clock = limit, window, clock  # store config
        self.hits: dict[str, deque[float]] = defaultdict(deque)  # timestamps per client

    def __call__(self, request: Request) -> None:  # FastAPI calls this per request
        key = request.client.host if request.client else "anon"  # identify client by IP
        now = self.clock()  # current time
        q = self.hits[key]  # that client's hits
        while q and q[0] <= now - self.window:  # drop hits older than window
            q.popleft()  # evict
        if len(q) >= self.limit:  # over limit?
            retry = math.ceil(self.window - (now - q[0]))  # seconds until a slot frees
            raise HTTPException(429, "Too Many Requests", headers={"Retry-After": str(retry)})  # reject
        q.append(now)  # record this hit

fake_now = [0.0]  # controllable clock so test is deterministic
limiter = SlidingWindowLimiter(limit=3, window=10, clock=lambda: fake_now[0])  # 3 req / 10 s

app = FastAPI()  # app

@app.get("/data", dependencies=[Depends(limiter)])  # protect route
async def data() -> dict[str, str]:  # handler
    return {"ok": "yes"}  # body

# ============================================
# TEST CASES
# ============================================
client = TestClient(app)  # client
print([client.get("/data").status_code for _ in range(5)])  # Expected: [200, 200, 200, 429, 429]
r = client.get("/data")  # still blocked
print(r.status_code, r.headers["retry-after"])  # Expected: 429 10
fake_now[0] = 11.0  # jump time forward 11 s
print(client.get("/data").status_code)  # Expected: 200 (window slid)
```

The deque holds hit times inside the window; `popleft()` evicts expired ones, so `len(q)` is the live count. Injecting `clock` lets tests jump time instead of sleeping. State lives in memory — per process only.
हिंदी: Clock को inject करने से test में sleep नहीं करना पड़ता; state memory में है, इसलिए multi-server पर Redis चाहिए।

## [Q231. CORS setup](../../py-practice/08-fastapi-web-questions/231-cors-setup.md)

**Q.**

Configure CORS in FastAPI for a frontend at `https://app.example.com` allowing credentials. Show what headers a normal request and a preflight (OPTIONS) get, what happens for a disallowed origin, and a regex setup for subdomains.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from fastapi import FastAPI  # app
from fastapi.middleware.cors import CORSMiddleware  # CORS middleware
from fastapi.testclient import TestClient  # client

app = FastAPI()  # app
app.add_middleware(  # Step 1: register CORS
    CORSMiddleware,  # the middleware class
    allow_origins=["https://app.example.com"],  # Step 2: whitelist exact origins (not "*" with cookies)
    allow_credentials=True,  # allow cookies/auth headers
    allow_methods=["GET", "POST"],  # allowed methods
    allow_headers=["Authorization", "Content-Type"],  # allowed request headers
    max_age=600,  # browser may cache preflight 10 min
)

@app.get("/hello")  # a route
async def hello() -> dict[str, str]:  # handler
    return {"hi": "there"}  # body

# ============================================
# TEST CASES
# ============================================
client = TestClient(app)  # client

# Simple request from an allowed origin
r = client.get("/hello", headers={"Origin": "https://app.example.com"})  # browser adds Origin
print(r.headers.get("access-control-allow-origin"))  # Expected: https://app.example.com
print(r.headers.get("access-control-allow-credentials"))  # Expected: true

# Request from a different origin: server still answers, but NO CORS header -> browser blocks it
r = client.get("/hello", headers={"Origin": "https://evil.com"})  # other origin
print(r.status_code, r.headers.get("access-control-allow-origin"))  # Expected: 200 None

# Preflight (OPTIONS) request
pre = client.options("/hello", headers={  # browser sends this before POST with JSON
    "Origin": "https://app.example.com",  # who is asking
    "Access-Control-Request-Method": "POST",  # method it wants
    "Access-Control-Request-Headers": "Authorization",  # header it wants
})
print(pre.status_code, pre.headers["access-control-allow-methods"])  # Expected: 200 GET, POST
print(pre.headers["access-control-max-age"])  # Expected: 600

# Disallowed method in preflight
bad = client.options("/hello", headers={"Origin": "https://app.example.com", "Access-Control-Request-Method": "DELETE"})  # DELETE not allowed
print(bad.status_code)  # Expected: 400
```

For an allowed origin the middleware echoes it back in `Access-Control-Allow-Origin`. A different origin still gets a 200 but no CORS header, so the browser (not the server) blocks it. Preflight is answered by the middleware itself without reaching your route.
हिंदी: Server अनुमति नहीं मिलने पर भी 200 देता है — block browser करता है, इसलिए curl पर CORS error नहीं दिखता।

## [Q232. Global error handlers](../../py-practice/08-fastapi-web-questions/232-global-error-handlers.md)

**Q.**

Make every error in a FastAPI app return the same JSON shape `{"error": {"code", "message"}}`: a custom `AppError`, `HTTPException` (including 404/405), validation errors (422) and unexpected crashes (500, without leaking details).

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from fastapi import FastAPI, Request, HTTPException  # web types
from fastapi.exceptions import RequestValidationError  # pydantic/validation errors
from fastapi.responses import JSONResponse  # custom response
from fastapi.testclient import TestClient  # client
from starlette.exceptions import HTTPException as StarletteHTTPException  # also covers 404/405

class AppError(Exception):  # our own domain exception
    def __init__(self, code: str, message: str, status: int = 400) -> None:  # fields
        self.code, self.message, self.status = code, message, status  # store

app = FastAPI()  # app

@app.exception_handler(AppError)  # Step 1: handle our custom error
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:  # handler
    return JSONResponse({"error": {"code": exc.code, "message": exc.message}}, status_code=exc.status)  # uniform shape

@app.exception_handler(StarletteHTTPException)  # Step 2: HTTPException + 404 + 405
async def http_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:  # handler
    return JSONResponse({"error": {"code": "http_error", "message": str(exc.detail)}}, status_code=exc.status_code)  # same shape

@app.exception_handler(RequestValidationError)  # Step 3: 422 validation errors
async def validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:  # handler
    fields = [".".join(str(p) for p in e["loc"]) for e in exc.errors()]  # which fields failed
    return JSONResponse({"error": {"code": "validation", "message": f"invalid: {fields}"}}, status_code=422)  # clean message

@app.exception_handler(Exception)  # Step 4: catch-all (becomes 500)
async def crash_handler(request: Request, exc: Exception) -> JSONResponse:  # handler
    return JSONResponse({"error": {"code": "internal", "message": "something went wrong"}}, status_code=500)  # hide internals

@app.get("/users/{uid}")  # route
async def get_user(uid: int) -> dict[str, int]:  # uid must be int
    if uid == 0:  # custom failure
        raise AppError("not_found", "user 0 missing", 404)  # our error
    if uid == 99:  # http failure
        raise HTTPException(403, "forbidden")  # builtin error
    if uid == 500:  # bug
        raise RuntimeError("boom secret")  # unexpected
    return {"id": uid}  # success

# ============================================
# TEST CASES
# ============================================
client = TestClient(app, raise_server_exceptions=False)  # False: let 500 handler respond
print(client.get("/users/0").status_code, client.get("/users/0").json())  # Expected: 404 {'error': {'code': 'not_found', 'message': 'user 0 missing'}}
print(client.get("/users/99").json())  # Expected: {'error': {'code': 'http_error', 'message': 'forbidden'}}
print(client.get("/users/abc").json())  # Expected: {'error': {'code': 'validation', 'message': "invalid: ['path.uid']"}}
print(client.get("/nope").json())  # Expected: {'error': {'code': 'http_error', 'message': 'Not Found'}}
print(client.get("/users/500").json())  # Expected: {'error': {'code': 'internal', 'message': 'something went wrong'}}
```

FastAPI looks up the handler by exception class (most specific first), so `AppError`, `RequestValidationError` and the catch-all `Exception` each get their own. `raise_server_exceptions=False` makes TestClient return the 500 response instead of re-raising.
हिंदी: Handler exception class से चुना जाता है; test में `raise_server_exceptions=False` रखो ताकि 500 response दिखे।

## [Q233. Response models and status codes](../../py-practice/08-fastapi-web-questions/233-response-models-and-status-codes.md)

**Q.**

Build a user API where the input model has a `password` but the response never does (`response_model`). Return `201` on create, `204` with no body on delete, and `404` for a missing user.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from fastapi import FastAPI, Response, status  # status constants
from fastapi.testclient import TestClient  # client
from pydantic import BaseModel  # models

class UserIn(BaseModel):  # what the client SENDS
    name: str  # public field
    password: str  # secret field

class UserOut(BaseModel):  # what the client RECEIVES
    id: int  # generated id
    name: str  # public field (no password!)

app = FastAPI()  # app
USERS: dict[int, dict] = {}  # fake db

@app.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)  # Step 1: filter output + 201
async def create(u: UserIn) -> dict:  # returns full dict incl. password
    uid = len(USERS) + 1  # new id
    USERS[uid] = {"id": uid, **u.model_dump()}  # store everything
    return USERS[uid]  # response_model strips password

@app.get("/users/{uid}", response_model=UserOut, responses={404: {"description": "Not found"}})  # document 404
async def read(uid: int, response: Response) -> dict | Response:  # may return early
    if uid not in USERS:  # missing
        return Response(status_code=404)  # bypasses response_model validation
    return USERS[uid]  # filtered again

@app.delete("/users/{uid}", status_code=status.HTTP_204_NO_CONTENT)  # 204 = no body
async def delete(uid: int) -> None:  # return nothing
    USERS.pop(uid, None)  # idempotent delete

# ============================================
# TEST CASES
# ============================================
client = TestClient(app)  # client
r = client.post("/users", json={"name": "ann", "password": "s3cret"})  # create
print(r.status_code, r.json())  # Expected: 201 {'id': 1, 'name': 'ann'}
print(client.get("/users/1").json())  # Expected: {'id': 1, 'name': 'ann'}
print(client.get("/users/7").status_code)  # Expected: 404
d = client.delete("/users/1")  # delete
print(d.status_code, repr(d.content))  # Expected: 204 b''
print(client.post("/users", json={"name": "x"}).status_code)  # Expected: 422 (password missing)
```

The route returns a dict containing `password`, but `response_model=UserOut` serialises only `id` and `name`. 204 must have an empty body, so the route returns `None`. Using separate In/Out models is the standard way to avoid leaking fields.
हिंदी: Input और Output के अलग models रखो — return में dict पूरा हो तब भी बाहर सिर्फ `UserOut` के fields जाते हैं।

## [Q234. Streaming response](../../py-practice/08-fastapi-web-questions/234-streaming-response.md)

**Q.**

Return a large or slow response in chunks using `StreamingResponse`: an async generator producing lines, a CSV download via a sync generator with `Content-Disposition`, and a file-like object.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio  # simulated I/O delay
import io  # in-memory file
from collections.abc import AsyncIterator, Iterator  # generator types
from fastapi import FastAPI  # app
from fastapi.responses import StreamingResponse  # streaming
from fastapi.testclient import TestClient  # client

app = FastAPI()  # app

async def number_stream(n: int) -> AsyncIterator[bytes]:  # async generator = chunks
    for i in range(n):  # produce n chunks
        await asyncio.sleep(0.01)  # simulate slow producer
        yield f"line {i}\n".encode()  # each yield is sent immediately

@app.get("/stream")  # route
async def stream(n: int = 3) -> StreamingResponse:  # returns streaming response
    return StreamingResponse(number_stream(n), media_type="text/plain")  # body is NOT built in memory

# ============================================
# TEST CASES
# ============================================
client = TestClient(app)  # client
with client.stream("GET", "/stream", params={"n": 3}) as r:  # stream on the client side too
    chunks = [c for c in r.iter_text()]  # read chunks as they arrive
    print(r.status_code, r.headers["content-type"])  # Expected: 200 text/plain; charset=utf-8
print("".join(chunks))  # Expected: line 0 / line 1 / line 2 (3 lines)
print(r.headers.get("content-length"))  # Expected: None (unknown length -> chunked)
```

The generator is iterated by the server while writing the response; each `yield` is flushed to the client. Sync generators run in a threadpool, async ones on the event loop. With no known length, the response has no `Content-Length` header.
हिंदी: हर `yield` तुरंत client को जाता है; length पता न होने से `Content-Length` header नहीं होता।

## [Q235. Server-sent events (SSE)](../../py-practice/08-fastapi-web-questions/235-server-sent-events-sse.md)

**Q.**

Implement a Server-Sent Events endpoint `/events` that pushes `tick` events with ids and then an `end` event. Format frames correctly (`id:`, `event:`, `data:` + blank line) and show how to stop when the client disconnects.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio  # simulated delay
import json  # encode data
from collections.abc import AsyncIterator  # type
from fastapi import FastAPI  # app
from fastapi.responses import StreamingResponse  # SSE is a streaming response
from fastapi.testclient import TestClient  # client

app = FastAPI()  # app

def sse(data: dict, event: str | None = None, id_: int | None = None) -> str:  # format one SSE frame
    out = ""  # build text
    if id_ is not None:  # optional id (for Last-Event-ID resume)
        out += f"id: {id_}\n"  # id line
    if event:  # optional event name
        out += f"event: {event}\n"  # event line
    out += f"data: {json.dumps(data)}\n\n"  # data line + BLANK LINE ends the frame
    return out  # frame text

async def ticker(n: int) -> AsyncIterator[str]:  # event source
    for i in range(1, n + 1):  # n ticks
        await asyncio.sleep(0.01)  # simulated wait for new data
        yield sse({"tick": i}, event="tick", id_=i)  # push one event
    yield sse({"done": True}, event="end")  # final event

@app.get("/events")  # route
async def events(n: int = 2) -> StreamingResponse:  # handler
    return StreamingResponse(  # SSE = streaming with special type
        ticker(n), media_type="text/event-stream",  # required content type
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},  # stop proxies buffering
    )

# ============================================
# TEST CASES
# ============================================
client = TestClient(app)  # client
r = client.get("/events", params={"n": 2})  # read whole stream (it ends)
print(r.headers["content-type"])  # Expected: text/event-stream; charset=utf-8
print(r.text)  # Expected: 3 frames (see below)
# id: 1
# event: tick
# data: {"tick": 1}
#
# id: 2
# event: tick
# data: {"tick": 2}
#
# event: end
# data: {"done": true}

# Parse like a browser EventSource would:
frames = [f for f in r.text.split("\n\n") if f]  # frames end with blank line
events = [dict(line.split(": ", 1) for line in f.splitlines()) for f in frames]  # key: value lines
print([e["event"] for e in events])  # Expected: ['tick', 'tick', 'end']
```

It is just a `StreamingResponse` with the right media type and frame format. The blank line (`\n\n`) ends a frame; `id:` lets the browser resume with `Last-Event-ID`. `no-cache` and `X-Accel-Buffering: no` stop proxies from buffering the stream.
हिंदी: SSE असल में `StreamingResponse` + सही format है; `\n\n` से frame खत्म होता है।

## [Q236. Testing with TestClient](../../py-practice/08-fastapi-web-questions/236-testing-with-testclient.md)

**Q.**

Write pytest tests for a small FastAPI items API using `TestClient`. Replace the real database dependency with an in-memory fake using `dependency_overrides`, and test the happy path plus 404, 409 and 422.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import pytest  # test runner (can run via python too)
from fastapi import FastAPI, Depends, HTTPException  # app bits
from fastapi.testclient import TestClient  # in-process client
from pydantic import BaseModel  # model

app = FastAPI()  # app under test

class Item(BaseModel):  # body model
    name: str  # name
    price: float  # price

def get_db() -> dict[int, Item]:  # real dependency (pretend: real database)
    raise RuntimeError("real DB not available in tests")  # would fail if not overridden

@app.post("/items/{item_id}", status_code=201)  # create
def create(item_id: int, item: Item, db: dict = Depends(get_db)) -> Item:  # uses dep
    if item_id in db:  # duplicate
        raise HTTPException(409, "exists")  # conflict
    db[item_id] = item  # save
    return item  # echo

@app.get("/items/{item_id}")  # read
def read(item_id: int, db: dict = Depends(get_db)) -> Item:  # uses dep
    if item_id not in db:  # missing
        raise HTTPException(404, "not found")  # 404
    return db[item_id]  # item

# ============================================
# TEST CASES
# ============================================
# ---- the tests ----
@pytest.fixture  # Step 1: fixture builds a fresh client + fake db per test
def client():  # fixture
    fake: dict[int, Item] = {}  # in-memory db
    app.dependency_overrides[get_db] = lambda: fake  # Step 2: swap dependency
    with TestClient(app) as c:  # Step 3: context manager also runs lifespan events
        yield c  # give client to test
    app.dependency_overrides.clear()  # Step 4: always clean up overrides

def test_create_and_read(client):  # happy path
    r = client.post("/items/1", json={"name": "pen", "price": 1.5})  # create
    assert r.status_code == 201  # created
    assert client.get("/items/1").json() == {"name": "pen", "price": 1.5}  # read back

def test_errors(client):  # failure paths
    assert client.get("/items/9").status_code == 404  # missing
    client.post("/items/1", json={"name": "a", "price": 1})  # first create
    assert client.post("/items/1", json={"name": "a", "price": 1}).status_code == 409  # duplicate
    assert client.post("/items/2", json={"name": "a"}).status_code == 422  # invalid body

if __name__ == "__main__":  # run tests when executed directly
    code = pytest.main([__file__, "-q", "-p", "no:cacheprovider"])  # Expected: 2 passed
    print("pytest exit code:", code)  # Expected: 0
```

The fixture builds a fresh fake dict per test so tests don't share state. `dependency_overrides[get_db]` replaces the real dependency everywhere it is used. `with TestClient(app)` also runs lifespan startup/shutdown.
हिंदी: हर test के लिए नया fake DB बनाओ और अंत में overrides साफ़ करो।

## [Q237. Async DB session (SQLAlchemy)](../../py-practice/08-fastapi-web-questions/237-async-db-session-sqlalchemy.md)

**Q.**

Wire SQLAlchemy 2.x async (`AsyncSession`) into FastAPI: one engine, a session-per-request dependency, create tables at startup, and create/read/list endpoints returning Pydantic models. Use in-memory SQLite (aiosqlite) so it runs anywhere.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections.abc import AsyncIterator  # dependency type
from contextlib import asynccontextmanager  # lifespan helper
from fastapi import FastAPI, Depends, HTTPException  # web
from fastapi.testclient import TestClient  # client
from pydantic import BaseModel, ConfigDict  # schemas
from sqlalchemy import select  # query builder
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine  # async ORM
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column  # ORM models
from sqlalchemy.pool import StaticPool  # keep ONE in-memory sqlite connection for the demo

engine = create_async_engine(  # Step 1: one engine per process
    "sqlite+aiosqlite:///:memory:", poolclass=StaticPool,  # in-memory db (use postgresql+asyncpg in prod)
    connect_args={"check_same_thread": False},  # allow cross-thread use
)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)  # Step 2: session factory (no expiry after commit)

class Base(DeclarativeBase):  # ORM base
    pass  # nothing needed

class User(Base):  # table
    __tablename__ = "users"  # table name
    id: Mapped[int] = mapped_column(primary_key=True)  # pk
    name: Mapped[str]  # name column

class UserOut(BaseModel):  # response schema
    model_config = ConfigDict(from_attributes=True)  # read from ORM objects
    id: int  # id
    name: str  # name

async def get_session() -> AsyncIterator[AsyncSession]:  # Step 3: one session PER REQUEST
    async with SessionLocal() as session:  # open session
        yield session  # give to route
    # leaving the block closes the session (returns connection to pool)

@asynccontextmanager  # startup/shutdown
async def lifespan(app: FastAPI) -> AsyncIterator[None]:  # lifespan
    async with engine.begin() as conn:  # startup: create tables
        await conn.run_sync(Base.metadata.create_all)  # DDL is sync -> run_sync
    yield  # app runs
    await engine.dispose()  # shutdown: close pool

app = FastAPI(lifespan=lifespan)  # app

@app.post("/users", response_model=UserOut, status_code=201)  # create
async def create(name: str, db: AsyncSession = Depends(get_session)) -> User:  # session injected
    user = User(name=name)  # new row
    db.add(user)  # stage
    await db.commit()  # write (await!)
    return user  # id filled in after commit

@app.get("/users/{uid}", response_model=UserOut)  # read
async def read(uid: int, db: AsyncSession = Depends(get_session)) -> User:  # session injected
    user = await db.get(User, uid)  # primary-key lookup
    if user is None:  # missing
        raise HTTPException(404, "not found")  # 404
    return user  # ORM -> schema

@app.get("/users", response_model=list[UserOut])  # list
async def list_users(db: AsyncSession = Depends(get_session)) -> list[User]:  # session injected
    result = await db.execute(select(User).order_by(User.id))  # SELECT
    return list(result.scalars().all())  # rows -> objects

# ============================================
# TEST CASES
# ============================================
with TestClient(app) as client:  # context manager runs lifespan
    print(client.post("/users", params={"name": "ann"}).json())  # Expected: {'id': 1, 'name': 'ann'}
    client.post("/users", params={"name": "bob"})  # second row
    print(client.get("/users").json())  # Expected: [{'id': 1, 'name': 'ann'}, {'id': 2, 'name': 'bob'}]
    print(client.get("/users/1").json())  # Expected: {'id': 1, 'name': 'ann'}
    print(client.get("/users/9").status_code)  # Expected: 404
```

`get_session` opens a session, yields it to the route and closes it afterwards, even on errors. `expire_on_commit=False` keeps attributes readable after `commit()` (async can't lazily reload). Table creation uses `run_sync` because DDL is sync API. Install `sqlalchemy[asyncio]`, `aiosqlite`.
हिंदी: `expire_on_commit=False` ज़रूरी है, वरना commit के बाद attributes पढ़ने पर async में error आता है।

## [Q238. OAuth2 password flow](../../py-practice/08-fastapi-web-questions/238-oauth2-password-flow.md)

**Q.**

Implement the OAuth2 password flow in FastAPI: `POST /token` takes form data (`username`, `password`) and returns a signed JWT `access_token`; `GET /me` is protected using `OAuth2PasswordBearer`. Handle wrong password, missing/invalid/expired tokens.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import hashlib  # password hashing (stdlib)
import hmac  # constant-time compare
from datetime import datetime, timedelta, timezone  # token expiry
from typing import Annotated  # Depends typing
import jwt  # PyJWT: pip install pyjwt
from fastapi import FastAPI, Depends, HTTPException, status  # web
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm  # OAuth2 helpers
from fastapi.testclient import TestClient  # client

SECRET = "change-me-use-env-var-and-32+bytes-long"  # signing key (never hardcode in prod)
ALGO = "HS256"  # signing algorithm

def hash_pw(pw: str) -> str:  # slow salted hash (use argon2/bcrypt in prod)
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), b"static-salt-demo", 10_000).hex()  # demo only

FAKE_USERS = {"ann": {"username": "ann", "hash": hash_pw("secret")}}  # fake db

app = FastAPI()  # app
oauth2 = OAuth2PasswordBearer(tokenUrl="token")  # Step 1: tells Swagger where to log in; extracts Bearer token

@app.post("/token")  # Step 2: login endpoint
async def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]) -> dict[str, str]:  # form-encoded body
    user = FAKE_USERS.get(form.username)  # find user
    ok = user is not None and hmac.compare_digest(user["hash"], hash_pw(form.password))  # verify password
    if not ok:  # wrong creds
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "bad credentials", headers={"WWW-Authenticate": "Bearer"})  # 401
    exp = datetime.now(timezone.utc) + timedelta(minutes=30)  # expiry time
    token = jwt.encode({"sub": form.username, "exp": exp}, SECRET, algorithm=ALGO)  # Step 3: sign JWT
    return {"access_token": token, "token_type": "bearer"}  # OAuth2 response shape

async def current_user(token: Annotated[str, Depends(oauth2)]) -> dict:  # Step 4: protect routes
    try:  # decode may fail
        payload = jwt.decode(token, SECRET, algorithms=[ALGO])  # checks signature + exp
    except jwt.PyJWTError:  # bad/expired token
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid token", headers={"WWW-Authenticate": "Bearer"})  # 401
    user = FAKE_USERS.get(payload.get("sub", ""))  # load user
    if user is None:  # deleted user
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "unknown user")  # 401
    return user  # inject

@app.get("/me")  # protected route
async def me(user: Annotated[dict, Depends(current_user)]) -> dict[str, str]:  # needs token
    return {"username": user["username"]}  # body

# ============================================
# TEST CASES
# ============================================
client = TestClient(app)  # client
print(client.get("/me").status_code)  # Expected: 401 (no token; Bearer header missing)
print(client.post("/token", data={"username": "ann", "password": "wrong"}).status_code)  # Expected: 401
r = client.post("/token", data={"username": "ann", "password": "secret"})  # correct login (form data, NOT json)
print(r.status_code, r.json()["token_type"])  # Expected: 200 bearer
tok = r.json()["access_token"]  # grab token
print(client.get("/me", headers={"Authorization": f"Bearer {tok}"}).json())  # Expected: {'username': 'ann'}
print(client.get("/me", headers={"Authorization": "Bearer garbage"}).json())  # Expected: {'detail': 'invalid token'}
print(client.post("/token", json={"username": "ann", "password": "secret"}).status_code)  # Expected: 422 (JSON not accepted)
```

The login form must be `application/x-www-form-urlencoded` (spec requirement) — JSON gives 422. `jwt.decode` checks signature AND `exp`, so expired or tampered tokens raise `PyJWTError` -> 401 with `WWW-Authenticate: Bearer`. Compare hashes with `hmac.compare_digest`.
हिंदी: Login form-encoded होना चाहिए (JSON नहीं); `jwt.decode` signature और expiry दोनों जाँचता है।

## [Q239. API Versioning with Routers](../../py-practice/08-fastapi-web-questions/239-api-versioning-with-routers.md)

**Q.**

Expose `/api/v1/users/{id}` and `/api/v2/users/{id}` from one FastAPI app using `APIRouter`.
v1 returns `{"id", "name"}`; v2 returns a richer shape `{"id", "full_name", "email"}`. Test with `TestClient` (no live server).

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from fastapi import APIRouter, FastAPI            # Step 1: import router + app classes
from fastapi.testclient import TestClient         # TestClient calls the app in-process

app = FastAPI()                                   # Step 2: create the main app

v1 = APIRouter(prefix="/v1", tags=["v1"])         # Step 3: router for version 1
v2 = APIRouter(prefix="/v2", tags=["v2"])         # router for version 2

@v1.get("/users/{user_id}")                       # GET /api/v1/users/{id}
def get_user_v1(user_id: int) -> dict:            # path param is validated as int
    return {"id": user_id, "name": "Aditya"}      # old, small response shape

@v2.get("/users/{user_id}")                       # GET /api/v2/users/{id}
def get_user_v2(user_id: int) -> dict:            # same path, new version
    return {                                      # new, richer response shape
        "id": user_id,                            # keep id
        "full_name": "Aditya Ranjan",             # name field was renamed
        "email": "a@example.com",                 # new field in v2
    }

app.include_router(v1, prefix="/api")             # Step 4: mount -> /api/v1/...
app.include_router(v2, prefix="/api")             # mount -> /api/v2/...

# ============================================
# TEST CASES
# ============================================
client = TestClient(app)                          # in-process client

r1 = client.get("/api/v1/users/7")                # call v1
print(r1.status_code, r1.json())                  # Expected: 200 {'id': 7, 'name': 'Aditya'}

r2 = client.get("/api/v2/users/7")                # call v2
print(r2.status_code, r2.json())                  # Expected: 200 {'id': 7, 'full_name': 'Aditya Ranjan', 'email': 'a@example.com'}

print(client.get("/api/v3/users/7").status_code)  # Expected: 404 (no such version)
print(client.get("/api/v1/users/abc").status_code)  # Expected: 422 (id must be int)
```

Final path = include_router prefix + router prefix + route path. Each router is an independent module, so v1 code never changes when v2 is added. Unknown versions fall through to 404.
हिंदी: Final URL = include prefix + router prefix + route path — v1 को छुए बिना v2 जुड़ जाता है।

## [Q240. Lifespan Events (Startup/Shutdown)](../../py-practice/08-fastapi-web-questions/240-lifespan-events-startup-shutdown.md)

**Q.**

Run code once at app startup (e.g. open a DB pool / load a model) and once at shutdown (close it) using FastAPI's modern `lifespan` — not the deprecated `@app.on_event`. Show the order with `TestClient`.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from contextlib import asynccontextmanager        # Step 1: helper to build async context manager
from fastapi import FastAPI, Request              # app + request type
from fastapi.testclient import TestClient         # in-process client

events: list[str] = []                            # record the order of events

@asynccontextmanager                              # turns the generator into a lifespan
async def lifespan(app: FastAPI):                 # FastAPI passes the app in
    events.append("startup: open pool")           # Step 2: runs BEFORE first request
    app.state.db = {"connected": True}            # store shared resource on app.state
    yield                                         # Step 3: app serves requests here
    app.state.db["connected"] = False             # Step 4: cleanup after last request
    events.append("shutdown: close pool")         # runs when app stops

app = FastAPI(lifespan=lifespan)                  # Step 5: register the lifespan

@app.get("/status")                               # simple route
def status(request: Request) -> dict:             # request gives access to app.state
    return {"db": request.app.state.db["connected"]}  # read the shared resource

# ============================================
# TEST CASES
# ============================================
with TestClient(app) as client:                   # `with` triggers startup + shutdown
    print(events)                                 # Expected: ['startup: open pool']
    print(client.get("/status").json())           # Expected: {'db': True}
print(events)                                     # Expected: ['startup: open pool', 'shutdown: close pool']
print(app.state.db)                               # Expected: {'connected': False}
```

Starlette enters the context manager when the server starts and exits it on shutdown, so setup/cleanup stay paired (like `with`). Without `with TestClient(app)`, lifespan does NOT run in tests.
हिंदी: Server start पर context में enter, बंद होने पर exit — tests में `with TestClient` ज़रूरी है।
