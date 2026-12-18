# Fastapi Q&A

## Start here for a five-year interview

**Q. An async endpoint blocks other FastAPI requests. How do you debug it?**

**A.** Reproduce with concurrent requests and check event-loop lag and traces. Replace synchronous I/O with an appropriate async driver or offload unavoidable blocking calls. Queue long CPU-heavy work and compare p95 and error rates.

**Q. Where do you create a shared HTTP client or database pool?**

**A.** Use lifespan to create and close process-level resources. Keep request sessions and units of work in request-scoped dependencies. Test startup failure, graceful shutdown and request isolation. [FastAPI lifespan](https://fastapi.tiangolo.com/advanced/events/)

**Q. How do you stop retries from creating duplicate orders?**

**A.** Scope an idempotency key to the caller and operation. Persist the request fingerprint and result atomically with the write. Reject reuse with a different body and test concurrent submissions and retry after commit.

## Important scenario Q&A

**Q. A FastAPI dependency returns data from another request. Where do you inspect lifetime?**

**A.** Check whether request-specific state lives in a shared service or cache. Keep shared clients separate from request context and test concurrent distinct callers.

**Q. A streaming response is cancelled when the client disconnects. What should the FastAPI code release?**

**A.** Finalize the iterator and close downstream connections or tasks, including cancellation paths. Reproduce with a fixture that disconnects while work is pending.

## [296. FastAPI — Complete Guide](../../python-notes/11-fastapi/296-fastapi-complete.md)

**Q1. How does FastAPI handle request validation automatically?**

**A.** FastAPI uses Pydantic models as request body type hints. When a request arrives: (1) Parse JSON body → Python dict. (2) Pydantic validates against the model schema (required fields, types, constraints). (3) If invalid: return 422 Unprocessable Entity with detailed error. (4) If valid: create Pydantic object and inject into endpoint function. Path params, query params also validated via type hints + `Path()`/`Query()` constraints. This eliminates manual validation code — declare the schema once, get validation + docs + serialization free.

**Q2. What are `Depends()` and dependency injection in FastAPI?**

**A.** `Depends(func)` tells FastAPI to call `func` and inject its return value into the endpoint. `async def get_db(): async with Session() as session: yield session` — `yield` makes it a context manager (auto-closes after request). `def endpoint(db: Session = Depends(get_db))` — FastAPI calls `get_db()` before the endpoint, injects result, calls cleanup after. Benefits: (1) Shared logic (auth check, DB session). (2) Testable — override with `app.dependency_overrides[get_db] = fake_get_db`. (3) Composable — dependencies can have their own dependencies.

**Q3. How do you implement JWT authentication in FastAPI?**

**A.** `from fastapi.security import OAuth2PasswordBearer; oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")`. Dependency: `async def get_current_user(token: str = Depends(oauth2_scheme)): payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"]); user = await db.get_user(payload["sub"]); return user`. Inject in endpoints: `user: User = Depends(get_current_user)`. Token endpoint: accepts `username/password`, returns `{"access_token": jwt_token, "token_type": "bearer"}`. Store token in `Authorization: Bearer <token>` header.

**Q4. What is `response_model` and why is it important?**

**A.** `response_model=UserPublicResponse` in `@app.get("/users/{id}", response_model=...)` does three things: (1) **Filters** response — only includes fields defined in `UserPublicResponse` (removes `password_hash`, internal fields). (2) **Validates** response data against the model (development safety net). (3) **Documents** — OpenAPI schema shows what the endpoint returns. Without `response_model`: return value is serialized as-is — may leak sensitive data. Always define a separate response model that excludes secrets.

**Q5. How does FastAPI's `lifespan` work and what should go in it?**

**A.** `lifespan` is a context manager that wraps the whole app lifecycle. Code before `yield` runs at startup (before first request); code after `yield` runs at shutdown. Put in startup: DB connection pool creation, Redis client init, ML model loading, cache warming. Put in shutdown: close connections, flush buffers, cleanup temp files. `lifespan` replaced the deprecated `@app.on_event("startup")` / `@app.on_event("shutdown")` decorators. Use `asynccontextmanager` decorator. Startup errors prevent the app from starting — good for fail-fast on misconfiguration.

**Q. Tricky interview question**

**Q**: What is the difference between `@app.get()` and `@app.post()` beyond HTTP method — what happens to routing, validation, and docs?

**A.** HTTP method matters for: (1) **Routing** — requests must match the method (`GET /users` ≠ `POST /users`). (2) **Body** — GET requests should have no body (params via query string). POST/PUT/PATCH have request body (validated by Pydantic). (3) **Caching** — GET is cacheable; POST is not. (4) **Idempotency** — GET/PUT/DELETE should be idempotent (same result on repeat). POST is not. (5) **OpenAPI docs** — FastAPI groups by method in `/docs`. REST convention: GET=read, POST=create, PUT=full-update, PATCH=partial, DELETE=remove.

## [297. FastAPI vs Flask vs Django](../../python-notes/11-fastapi/297-fastapi-vs-flask-vs-django.md)

**Q1. Why is FastAPI considered fast?**

**A.** It runs on ASGI (uvicorn/uvloop) and Starlette, uses Pydantic v2 with a Rust core for validation, and handles I/O concurrently with `async`. For CPU-heavy work it is no faster than others.

**Q2. What are WSGI and ASGI?**

**A.** WSGI is the old synchronous Python web interface (Flask, classic Django). ASGI is the async successor supporting WebSockets and long-lived connections (FastAPI, Starlette, Django 3.0+ optional).

**Q3. Does FastAPI replace Django?**

**A.** No. Django is a full-stack framework with ORM, admin, auth and migrations. FastAPI covers the HTTP/API layer only, so you add SQLAlchemy, Alembic and auth yourself.

**Q4. Can Flask do async?**

**A.** Flask 2+ supports `async def` views, but each request still runs in a worker thread/greenlet with WSGI, so you do not get the full concurrency of an ASGI server.

**Q5. Which would you pick for an ML model serving API and why?**

**A.** FastAPI: Pydantic models document inputs, async handles many waiting clients, `/docs` helps frontend teams, and it streams responses easily.

**Q. Tricky interview question**

**Q**: Same request `GET /users/abc` to both apps above. What status does each return and why?

```python
# Flask route: "/users/<int:uid>"
# FastAPI route: "/users/{uid}" with uid: int
# Request: GET /users/abc
```

**A.**

```
Flask   -> 404 (the int converter does not match "abc", so no route exists)
FastAPI -> 422 (route matches, then validation fails: type 'int_parsing')
```
In Flask, validation is part of URL matching, so a bad value looks like "page not found". In FastAPI the route matches first and then Pydantic validates the value, giving a detailed, machine readable 422 error. (Verified by running both.)

## [298. FastAPI Performance](../../python-notes/11-fastapi/298-fastapi-performance.md)

**Q1. What makes FastAPI fast?**

**A.** ASGI + uvicorn (uvloop, httptools), Starlette's lean core, Pydantic v2's Rust validation, and async I/O. The big wins come from not blocking the loop and from caching and DB tuning.

**Q2. How does FastAPI run a plain `def` endpoint?**

**A.** In a threadpool (AnyIO, 40 threads by default), so blocking code does not stop the event loop.

**Q3. How do you use multiple CPU cores?**

**A.** Run several worker processes: `uvicorn --workers 4` or gunicorn with `UvicornWorker`. Each process has its own event loop and memory; shared state needs Redis or a database.

**Q4. Is `orjson` still needed?**

**A.** FastAPI's `ORJSONResponse` was a common speed-up but is deprecated in newer versions because with a response model FastAPI serializes via Pydantic's Rust serializer directly. Prefer a return type or `response_model`.

**Q5. What are quick wins for latency?**

**A.** Async DB driver, connection pooling, caching (Redis), pagination, `response_model` to trim data, gzip middleware for big JSON, and moving slow work to background tasks or queues.

**Q. Tricky interview question**

**Q**: Which two of these handlers can serve 10 simultaneous 0.2 s requests in about 0.2 s?

```python
@app.get("/a")
async def a(): await asyncio.sleep(0.2)
@app.get("/b")
async def b(): time.sleep(0.2)
@app.get("/c")
def c(): time.sleep(0.2)
```

**A.**

```
/a -> ~0.20 s   (event loop is free during await)
/b -> ~2.05 s   (blocks the loop: requests run one after another)
/c -> ~0.23 s   (plain def goes to the threadpool, 40 threads by default)
```
So `/a` and `/c`. Surprising point: a plain `def` with blocking code is better than `async def` with blocking code. But with more than ~40 concurrent blocking requests, `/c` would also start queueing. (Timings measured on this machine.)

## [299. Installing + First App](../../python-notes/11-fastapi/299-installing-first-app.md)

**Q1. What is the difference between FastAPI and uvicorn?**

**A.** FastAPI is the application framework (routes, validation). Uvicorn is the ASGI server that listens on a port and calls the app. You need both.

**Q2. What does `fastapi dev` do?**

**A.** It is the FastAPI CLI (from `fastapi[standard]`). It runs your app with auto reload for development. `fastapi run` is the production mode without reload.

**Q3. Where are the automatic docs?**

**A.** Swagger UI at `/docs`, ReDoc at `/redoc`, raw schema at `/openapi.json`. You can change or disable them with `docs_url`, `redoc_url`, `openapi_url`.

**Q4. Why use `TestClient` as a context manager (`with TestClient(app) as c`)?**

**A.** The `with` block runs the lifespan startup and shutdown events. Without it, startup code does not run.

**Q5. Should handlers be `def` or `async def`?**

**A.** `async def` if you use `await` with async libraries; otherwise `def` (FastAPI runs it in a threadpool). See topic 298.

**Q. Tricky interview question**

**Q**: What does each of these requests return?

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient
app = FastAPI()

@app.get("/")
def root(): return {"message": "Hello FastAPI"}

c = TestClient(app)
print(c.get("/nope").status_code)
print(c.post("/").status_code)
print(c.get("/").headers["content-type"])
print(c.get("/openapi.json").status_code)
```

**A.**

```
404
405
application/json
200
```
Unknown path gives 404. A known path with the wrong method gives 405 (not 404), because the route exists. The dict becomes `application/json`. The OpenAPI schema is served automatically at `/openapi.json`.

## [300. Path Parameters](../../python-notes/11-fastapi/300-path-parameters.md)

**Q1. How does FastAPI know a function argument is a path parameter?**

**A.** Its name appears in the route path in curly braces. Arguments not in the path are query parameters (or body, if they are Pydantic models).

**Q2. How do you restrict a path parameter to certain values?**

**A.** Use an `Enum` type (a bad value gives 422) or `Literal["a", "b"]`.

**Q3. How do you add validation rules and docs to a path parameter?**

**A.** `Annotated[int, Path(ge=1, le=100, description="...")]`. Path parameters are always required, so they cannot have defaults.

**Q4. How can a path parameter contain slashes?**

**A.** `/files/{file_path:path}` (Starlette's `path` convertor).

**Q5. What status code is returned for a bad path parameter?**

**A.** 422 Unprocessable Content with a JSON body listing `loc`, `msg`, `type` for each error. (If the route itself doesn't exist it is 404.)

**Q. Tricky interview question**

**Q**: Given the code below, what do `GET /orders/me` and `GET /orders/me2` return?

```python
@app.get("/orders/{order_id}")
def get_order(order_id: int): return {"order_id": order_id}

@app.get("/orders/me")
def me(): return {"order": "mine"}
```

**A.**

```
GET /orders/me  -> 422  (the dynamic route is first, "me" cannot be an int; /orders/me is never reached)
GET /orders/me2 -> 422  (same reason)
```
FastAPI matches routes in declaration order. The first route matches any string in that segment, validation fails, and FastAPI does not "fall back" to the next route. Fix: declare `/orders/me` first. (Verified in the correct order, `/orders/me` returns `{'order': "current user's"}`.)

## [301. Query Parameters](../../python-notes/11-fastapi/301-query-parameters.md)

**Q1. How does FastAPI decide between path, query and body?**

**A.** In the path braces = path param. Simple type (int, str, bool) not in the path = query param. Pydantic model = request body.

**Q2. How do you make a query parameter required?**

**A.** Give it no default: `q: str`. For optional use `q: str | None = None`.

**Q3. How do you accept a list in the query string?**

**A.** `tags: Annotated[list[str] | None, Query()] = None`; the client sends `?tags=a&tags=b`.

**Q4. What is the difference between `Query(ge=1)` and `Field(ge=1)`?**

**A.** `Query` is for a single function argument in the URL. `Field` is for a field inside a Pydantic model (body, or a query model with `Query()`).

**Q5. What happens to unknown query parameters?**

**A.** Ignored by default. With a Pydantic query model, set `model_config = {"extra": "forbid"}` to reject them with 422.

**Q. Tricky interview question**

**Q**: What does the endpoint return for each request?

```python
@app.get("/s")
def s(flag: bool = False, n: int = 1):
    return {"flag": flag, "n": n}

# 1) GET /s?flag=yes
# 2) GET /s?flag=maybe
# 3) GET /s?n=1.0
# 4) GET /s?n=1.5
```

**A.**

```
1) 200 {'flag': True, 'n': 1}          ("yes", "true", "on", "1" -> True)
2) 422 bool_parsing                     ("maybe" is not a boolean)
3) 200 {'flag': False, 'n': 1}          (1.0 is a whole number so it is accepted as int 1)
4) 422 int_parsing                      ("1.5" is not a valid integer string)
```
Pydantic's default (lax) mode converts compatible strings, but rejects lossy conversions. Query values always arrive as text, so `"1.0"` is accepted (whole number) and `"1.5"` fails with `int_parsing`. (All four verified by running. Python float `12.5` passed directly to a model fails with `int_from_float` instead, see topic 305.)

## [302. Request Body (Pydantic)](../../python-notes/11-fastapi/302-request-body-pydantic.md)

**Q1. How does FastAPI know a parameter is the request body?**

**A.** When its type is a Pydantic model (or `Body()` is used). Simple types are query parameters, names in the path are path parameters.

**Q2. Which HTTP status for invalid body data?**

**A.** 422 Unprocessable Content, with a `detail` list of errors, each with `loc`, `msg` and `type`. Invalid JSON syntax is also 422 (`json_invalid`).

**Q3. How do you make a field optional?**

**A.** Give it a default, e.g. `note: str | None = None`. Without a default it is required, even when its type allows `None` (Pydantic v2).

**Q4. How do you read the body as a dict?**

**A.** `order.model_dump()` (Pydantic v2). The old `.dict()` is deprecated.

**Q5. How do you accept raw bytes or a file?**

**A.** Use `Request` and `await request.body()`, or `UploadFile` for multipart file uploads (needs `python-multipart`).

**Q. Tricky interview question**

**Q**: A route has two body parameters. What JSON must the client send?

```python
@app.put("/orders/{oid}")
def update(oid: int, order: OrderIn, priority: Annotated[int, Body()] = 0): ...
```

**A.**

```json
{"order": { "items": [...], "address": {...} }, "priority": 3}
```
With exactly one body model, the JSON is the model itself. With two or more body parameters, FastAPI "embeds" them: each parameter name becomes a key. Sending the flat `OrderIn` JSON here would give 422 (field `order` missing). You can force embedding for one parameter with `Body(embed=True)`. (Verified: returns `200 {'oid': 5, 'priority': 3, 'n': 2}`.)

## [303. Pydantic Models — Complete Guide](../../python-notes/11-fastapi/303-pydantic.md)

**Q1. What is the difference between Pydantic v1 and v2?**

**A.** v2 (released 2023) is rewritten in Rust — 5-50x faster validation. Key changes: `@validator` → `@field_validator` (must be `@classmethod`), `@root_validator` → `@model_validator`, `.dict()` → `.model_dump()`, `.json()` → `.model_dump_json()`, `parse_obj()` → `model_validate()`, `class Config` → `model_config = ConfigDict(...)`, `orm_mode = True` → `from_attributes = True`. v2 is stricter about type coercion by default.

**Q2. What is `model_config` and what are the most important settings?**

**A.** `model_config = ConfigDict(...)` replaces v1's inner `class Config`. Key settings: `frozen=True` (immutable instances, enables hashing), `extra="forbid"` (raise on unknown fields), `extra="ignore"` (silently drop unknown fields, default), `str_strip_whitespace=True` (auto-strip strings), `from_attributes=True` (allows ORM objects as input — was `orm_mode=True` in v1), `populate_by_name=True` (allow both alias and field name).

**Q3. What is the difference between `field_validator` and `model_validator`?**

**A.** `@field_validator("field_name")` validates a single field — receives the field value, returns the validated/transformed value. `@model_validator(mode="after")` runs after all fields are set — receives the full model instance, can access multiple fields and their relationships. `mode="before"` runs before individual field validators, receives raw input data as a dict.

**Q4. How does FastAPI use Pydantic for request validation?**

**A.** FastAPI inspects function parameter types. If a parameter is `body: SomeModel`, FastAPI: reads the JSON body, passes it to `SomeModel.model_validate(body_dict)`, and if `ValidationError` is raised → returns `422 Unprocessable Entity` with structured error details automatically. If a parameter is a query/path param with type annotation, FastAPI validates it individually. Response models (`response_model=SomeModel`) filter and serialize the return value.

**Q5. What is `Annotated` and how does it work with Pydantic's `Field`?**

**A.** `Annotated[type, metadata]` is a Python typing construct that attaches metadata to a type without changing its meaning. Pydantic reads the metadata: `Annotated[int, Field(gt=0)]` means "int, validated with `gt=0`". This allows creating reusable type aliases: `PositiveInt = Annotated[int, Field(gt=0, description="Must be positive")]` — use it in multiple models without repeating the Field kwargs.

**Q. Tricky interview question**

```python
from pydantic import BaseModel
from typing import Optional

class Child(BaseModel):
    name: str

class Parent(BaseModel):
    name: str
    child: Optional[Child] = None

# What happens here?
p = Parent(name="Amit", child={"name": "Aarav"})
print(type(p.child))
print(p.child.name)
```

**A.**

- `type(p.child)` → `<class 'Child'>` — NOT `dict`!
- Pydantic automatically converts the nested dict `{"name": "Aarav"}` to a `Child` instance.
- This is Pydantic's **model coercion**: nested models are automatically validated and converted from dicts.

## [304. Pydantic Validators](../../python-notes/11-fastapi/304-pydantic-validators.md)

**Q1. What is the difference between `mode="before"` and `mode="after"`?**

**A.** `before` receives the raw input (any type) and runs before Pydantic's conversion. `after` receives the already converted and constrained value, so it is type safe and the usual choice.

**Q2. field_validator vs model_validator?**

**A.** `field_validator` handles one field. `model_validator` sees the whole model (after mode: the instance; before mode: the raw dict) and is used for cross-field rules like password matching.

**Q3. How do you reuse a rule across many models?**

**A.** Put it in a function and attach with `Annotated[int, AfterValidator(fn)]`, or define a type alias once (`EvenInt = Annotated[int, AfterValidator(must_be_even)]`).

**Q4. How does Pydantic v2 differ from v1 here?**

**A.** v1 used `@validator` and `@root_validator`; v2 uses `@field_validator` (with `@classmethod`) and `@model_validator`. The v1 names still exist but are deprecated.

**Q5. Should validators call the database?**

**A.** Avoid it. Validators should be fast, pure and testable. Do uniqueness checks in the service layer and return 409 Conflict.

**Q. Tricky interview question**

**Q**: A model has a field validator that strips the name and a `min_length=3` constraint. In which order do things run for `Annotated[str, BeforeValidator(strip_str), Field(min_length=3)]` with input `"  ab  "`?

```python
class M(BaseModel):
    username: Annotated[str, BeforeValidator(strip_str), Field(min_length=3)]

M(username="  ab  ")
```

**A.**

```
BeforeValidator strips -> "ab"
Field(min_length=3) is checked on "ab" -> fails: too_short
```
So `"  ab  "` (6 characters raw) is rejected, because the before-validator runs first and cleans the value before constraints apply. Order matters: `before` -> Pydantic type/constraint checks -> `after` validators -> model validators. (From the run above, input `"ab"` gave `too_short`.) A common follow-up: the model-level validator never runs when any field fails.

## [305. Pydantic v1 vs v2](../../python-notes/11-fastapi/305-pydantic-v1-vs-v2.md)

**Q1. Why is v2 faster?**

**A.** The core validation and serialization logic is written in Rust (`pydantic-core`). Python only builds the schema once at class creation. Typical speed-ups are 5-50x depending on the model.

**Q2. What is the most dangerous behaviour change?**

**A.** `Optional[X]` no longer implies a default of `None`. Code that relied on omitted fields now fails with `missing`. Also the stricter int/float coercion (no silent truncation).

**Q3. How do you migrate step by step?**

**A.** Pin Pydantic to the latest 1.10, fix warnings, upgrade FastAPI and Pydantic to v2, run `bump-pydantic`, replace renamed methods, add `= None` defaults, fix validators, run tests, and use `pydantic.v1` only for leftovers.

**Q4. What is `TypeAdapter`?**

**A.** A v2 tool to validate or serialize any type (not just models), e.g. `TypeAdapter(list[int]).validate_python(data)`. Replaces v1's `parse_obj_as`.

**Q5. What replaced `Config` and `orm_mode`?**

**A.** `model_config = ConfigDict(...)` and `from_attributes=True`.

**Q. Tricky interview question**

**Q**: What does each line print in Pydantic v2?

```python
class A(BaseModel):
    n: int

for v in ("12", 12.0, 12.5, True):
    try: print(A(n=v).n)
    except ValidationError as e: print("error")
```

**A.**

```
12
12
error      (12.5 would lose the .5, type: int_from_float)
1
```
Lax mode converts when no information is lost: the string `"12"` and the float `12.0` are fine. `12.5` is rejected. `True` becomes `1` in lax mode (bool is an int subclass); with `ConfigDict(strict=True)` the string, both floats and the bool are all rejected (`int_type`; verified), and only a real `int` passes. In v1, `12.5` would be silently truncated to `12`. (Verified by running.)

## [306. Response Models](../../python-notes/11-fastapi/306-response-models.md)

**Q1. What does `response_model` do?**

**A.** It validates and filters the returned data against a Pydantic type, drops extra fields, converts to JSON and documents the response in OpenAPI.

**Q2. `response_model=` vs a return type annotation?**

**A.** Both work. If both are present, `response_model` wins. The annotation lets editors and type checkers see the real type, and is the modern style. Use `response_model=` when the function returns something different (an ORM object or `dict`).

**Q3. How do you hide the password in a response?**

**A.** Use a separate output model without the password field (a whitelist). `response_model_exclude={"password"}` also works, but a separate model is safer.

**Q4. What happens when the returned data does not match the model?**

**A.** FastAPI raises `ResponseValidationError`, the client gets a 500 Internal Server Error and the bad data is never sent. This is a server bug, not a client bug.

**Q5. How do you return a raw `Response` without filtering?**

**A.** Return a `Response` subclass directly (FastAPI skips validation), and use `response_model=None` if the annotation would otherwise be treated as a model.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

class Out(BaseModel):
    a: int
    b: Optional[int] = None

@app.get("/x", response_model=Out)
def x() -> dict:
    return {"a": 1, "c": 3}

@app.get("/y", response_model=Out, response_model_exclude_unset=True)
def y() -> dict:
    return {"a": 1, "b": None}

c = TestClient(app)
print(c.get("/x").json())
print(c.get("/y").json())
```

**A.**

```
{'a': 1, 'b': None}
{'a': 1, 'b': None}
```
In `/x` the extra key `c` is dropped and `b` takes its default `None`. In `/y` we explicitly passed `b=None`, so it counts as "set" and stays in the output. `exclude_unset` only removes fields that were never provided.

## [307. Status Codes in FastAPI](../../python-notes/11-fastapi/307-status-codes-in-fastapi.md)

**Q1. Difference between 200, 201 and 204?**

**A.** 200 is generic success with a body. 201 means a new resource was created (often with the new object). 204 means success with no body (typical for DELETE).

**Q2. 401 vs 403?**

**A.** 401 Unauthorized means the client is not authenticated (missing/invalid credentials, add `WWW-Authenticate`). 403 Forbidden means authenticated but not allowed.

**Q3. Why 422 and not 400 for bad input in FastAPI?**

**A.** 422 Unprocessable Entity means the JSON is well-formed but fails validation. FastAPI uses it with an `errors` list in `detail`. Malformed JSON gives 422 too (body parse error). Newer Starlette versions rename the constant to `HTTP_422_UNPROCESSABLE_CONTENT`.

**Q4. How do you change the status code inside the function?**

**A.** Add a `response: Response` parameter and set `response.status_code = ...`, or return a `JSONResponse(status_code=...)` directly.

**Q5. What is `HTTPException` vs a plain `raise Exception`?**

**A.** `HTTPException` is converted into a proper JSON response with the chosen code. A plain exception becomes a 500 Internal Server Error and may leak in logs.

**Q. Tricky interview question**

**Q**: What status code does the client get?

```python
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/a", status_code=201)
def a():
    return {"x": 1}

@app.get("/b", status_code=201)
def b():
    raise HTTPException(status_code=404, detail="no")

@app.get("/c")
def c(n: int):
    return {"n": n}

cl = TestClient(app)
print(cl.get("/a").status_code, cl.get("/b").status_code, cl.get("/c?n=abc").status_code)
```

**A.**

```
201 404 422
```
The decorator code is only the code for a normal return. A raised `HTTPException` overrides it (404). `n=abc` is not an int, so FastAPI rejects the request with 422 before your function even runs.

## [308. HTTP Methods](../../python-notes/11-fastapi/308-http-methods.md)

**Q1. What does "safe" and "idempotent" mean?**

**A.** Safe means it does not change server state (GET, HEAD, OPTIONS). Idempotent means repeating it has the same effect as doing it once (GET, PUT, DELETE, HEAD, OPTIONS). POST and PATCH are generally not idempotent.

**Q2. PUT vs PATCH?**

**A.** PUT replaces the whole resource, so the client sends all fields. PATCH changes only the fields sent. In FastAPI use a model with optional fields and `model_dump(exclude_unset=True)` for PATCH.

**Q3. How do you make POST safe to retry?**

**A.** Use an idempotency key header. The server stores the first response under that key and replays it for retries (Stripe/Razorpay pattern).

**Q4. What is 405 and how is it different from 404?**

**A.** 404 means the path does not exist. 405 means the path exists but not for that method; the response has an `Allow` header listing valid methods.

**Q5. Why does a browser send OPTIONS?**

**A.** For CORS preflight, before a cross-origin request with custom headers or non-simple methods. In FastAPI add `CORSMiddleware` to answer it.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()
counter = {"n": 0}

@app.post("/inc")
def inc():
    counter["n"] += 1
    return counter["n"]

@app.put("/set")
def set_(v: int):
    counter["n"] = v
    return counter["n"]

c = TestClient(app)
print([c.post("/inc").json() for _ in range(3)])
print([c.put("/set", params={"v": 5}).json() for _ in range(3)])
print(c.get("/inc").status_code)
```

**A.**

```
[1, 2, 3]
[5, 5, 5]
405
```
POST is not idempotent: repeating it changes state every time. PUT is idempotent: the same call repeated gives the same final state. A GET to a POST-only path returns 405 Method Not Allowed, not 404, because the path exists.

## [309. Form Data + File Upload](../../python-notes/11-fastapi/309-form-data-file-upload.md)

**Q1. `bytes` vs `UploadFile` for file parameters?**

**A.** `bytes` reads the whole file into memory (fine for tiny files). `UploadFile` uses a spooled temp file (memory first, then disk), exposes `filename`, `content_type`, and async `read/write/seek/close`, and is the right choice for most uploads.

**Q2. Why does FastAPI need `python-multipart`?**

**A.** FastAPI/Starlette do not bundle a multipart parser. Without the package, any `Form`/`File` usage raises an error at startup.

**Q3. How do you limit upload size?**

**A.** Check `Content-Length` early (a proxy like nginx `client_max_body_size` is best), and count bytes while streaming chunks in your code; raise 413 when over the limit. Newer Starlette also lets you set multipart limits.

**Q4. Can I send JSON and a file in one request?**

**A.** Not as a JSON body. Send the JSON as a string field in the form and parse it with `Json`/`json.loads` or a validator, or upload the file separately.

**Q5. How do you accept many files?**

**A.** Declare `files: list[UploadFile]` and send multiple parts with the same field name.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import FastAPI, Form
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()

class Item(BaseModel):
    name: str

@app.post("/a")
def a(name: str = Form()):
    return {"name": name}

@app.post("/b")
def b(item: Item):
    return item

c = TestClient(app)
print(c.post("/a", data={"name": "x"}).status_code)
print(c.post("/a", json={"name": "x"}).status_code)
print(c.post("/b", data={"name": "x"}).status_code)
```

**A.**

```
200
422
422
```
Each endpoint accepts only its own encoding. `/a` expects form fields, so JSON fails (422). `/b` expects a JSON body, so form data fails (422). That is why you cannot mix `Form` and a JSON `Body` in one route.

## [310. Headers + Cookies](../../python-notes/11-fastapi/310-headers-cookies.md)

**Q1. How does FastAPI map `x_token` to a header?**

**A.** It converts underscores to hyphens and matches case-insensitively, so `x_token` reads `X-Token`. Turn this off with `convert_underscores=False`, or use `alias=` for an exact name.

**Q2. What do `HttpOnly`, `Secure` and `SameSite` do?**

**A.** `HttpOnly` hides the cookie from JavaScript (stops XSS theft). `Secure` sends it over HTTPS only. `SameSite` limits cross-site sending (defends against CSRF).

**Q3. Header vs Cookie vs Query for auth?**

**A.** APIs for apps use the `Authorization` header (not logged in URLs like query strings). Browser web apps often use HttpOnly cookies (sent automatically, need CSRF protection). Never put secrets in the query string.

**Q4. How do you set a response header?**

**A.** Add a `response: Response` parameter and use `response.headers[...] = ...`, or return a `JSONResponse(headers={...})`, or use middleware for all routes.

**Q5. How do you read all headers at once?**

**A.** Add a `request: Request` parameter and use `request.headers` (case-insensitive mapping) and `request.cookies`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import FastAPI, Header
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/a")
def a(user_agent: str = Header(), my_key: str = Header(convert_underscores=False, default="none")):
    return {"ua": user_agent, "key": my_key}

c = TestClient(app)
print(c.get("/a", headers={"User-Agent": "u", "My-Key": "k1", "my_key": "k2"}).json())
```

**A.**

```
{'ua': 'u', 'key': 'k2'}
```
`user_agent` maps to `user-agent` (case-insensitive). With `convert_underscores=False`, `my_key` is looked up as the literal name `my_key`, so `My-Key: k1` is ignored and `k2` is used. (Underscore headers are blocked by some proxies such as nginx by default, which is why the conversion exists.)

## [311. Dependency Injection in FastAPI — Complete Guide](../../python-notes/11-fastapi/311-dependency-injection.md)

**Q1. What is the difference between `Depends()` and middleware?**

**A.** `Depends()` is for route-specific dependencies — injected only when needed, returns a value the route can use, participates in the type system, easy to mock in tests. Middleware applies to ALL requests before routing, can't return values to routes, runs regardless of route. Use `Depends()` for: auth, DB sessions, pagination, rate limiting per route. Use middleware for: logging all requests, adding headers, CORS.

**Q2. How do you test a route that uses `Depends()`?**

**A.** Override the dependency in `TestClient`. FastAPI's `app.dependency_overrides[original_dep] = mock_dep` replaces the dependency for testing. This lets you inject a fake DB session, a mock user, etc. without a real DB connection:
```python
app.dependency_overrides[get_db] = lambda: fake_db_session
app.dependency_overrides[get_current_user] = lambda: TokenData(user_id=1, role="admin")
client = TestClient(app)
response = client.get("/admin/users")
```

**Q3. What is a `yield` dependency vs a regular `return` dependency?**

**A.** `yield` dependency (generator function): the code before `yield` is setup, the yielded value is the injected dependency, the code after `yield` runs as cleanup after the request completes. Use for DB sessions, file handles, any resource needing cleanup. `return` dependency: simpler, just returns a value. Use for pure transformations (pagination params, config values).

**Q4. Can dependencies have their own dependencies?**

**A.** Yes — sub-dependencies. FastAPI builds a dependency graph and resolves it in the right order. `get_current_user` can `Depends(get_db)` and `Depends(oauth2_scheme)`. FastAPI calls them all, caches results, and injects them in the right order. There's no explicit limit to nesting depth.

**Q5. What is `Annotated` and how does it improve dependency injection?**

**A.** `Annotated[Type, Depends(func)]` is a modern (Python 3.9+) way to declare dependencies using type hints. `DbDep = Annotated[AsyncSession, Depends(get_db)]` — then use `db: DbDep` in routes. Benefits: cleaner syntax (no default value needed), reusable type alias across many routes, works better with type checkers than `db = Depends(get_db)`.

**Q. Tricky interview question**

```python
from fastapi import FastAPI, Depends

def dep_a() -> str:
    print("dep_a called")
    return "A"

def dep_b(a: str = Depends(dep_a)) -> str:
    print(f"dep_b called, got: {a}")
    return f"B({a})"

def dep_c(a: str = Depends(dep_a)) -> str:
    print(f"dep_c called, got: {a}")
    return f"C({a})"

app = FastAPI()

@app.get("/test")
def endpoint(b: str = Depends(dep_b), c: str = Depends(dep_c)):
    return {"b": b, "c": c}
```
What happens when `/test` is called? How many times is `dep_a` called?

**A.** `dep_a` is called **ONCE**, not twice. FastAPI caches dependency results within a single request — if the same dependency appears multiple times in the dependency graph, it's resolved once and the result is reused. This is called dependency caching (controlled by `use_cache=True` default in `Depends()`). You can disable with `Depends(dep_a, use_cache=False)` if you need fresh calls.

## [312. Dependencies — Complete Guide](../../python-notes/11-fastapi/312-dependencies-complete-guide.md)

**Q1. What is a dependency in FastAPI?**

**A.** Any callable (function, class, async function, generator) used with `Depends()`. FastAPI resolves its parameters, calls it and injects the result.

**Q2. Function vs class dependency?**

**A.** A function is simple. A class groups related query params into an object (`Depends()` with no argument uses the class itself) and can keep helper methods. Both are just callables.

**Q3. Where can dependencies be declared?**

**A.** As a parameter, in the decorator `dependencies=[...]`, on an `APIRouter(dependencies=[...])`, and on `FastAPI(dependencies=[...])`.

**Q4. How do dependencies help testing?**

**A.** `app.dependency_overrides[real] = fake` swaps any dependency (DB, auth, clock) with a fake, with no changes to route code.

**Q5. Sync vs async dependencies?**

**A.** Both work. Sync ones run in a thread pool, async ones run on the event loop. Do not block the loop inside `async def`.

**Q. Tricky interview question**

**Q**: What does this print?

```python
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()
count = {"n": 0}

def counter():
    count["n"] += 1
    return count["n"]

@app.get("/x")
def x(a: int = Depends(counter), b: int = Depends(counter)):
    return [a, b]

c = TestClient(app)
print(c.get("/x").json(), c.get("/x").json())
```

**A.**

```
[1, 1] [2, 2]
```
Within one request the same dependency is cached, so `a` and `b` are both 1. A new request starts with a fresh cache, so the function runs again and returns 2 for both.

## [313. Sub-dependencies](../../python-notes/11-fastapi/313-sub-dependencies.md)

**Q1. How deep can sub-dependencies go?**

**A.** As deep as you need, as long as there is no cycle. FastAPI builds a dependency tree/graph once at startup per route and resolves it per request.

**Q2. Is a shared sub-dependency executed multiple times?**

**A.** No. Within one request the result is cached by the callable (and its scopes), so a diamond runs the root once. `use_cache=False` turns this off.

**Q3. What if a sub-dependency raises `HTTPException`?**

**A.** The chain stops immediately, later dependencies and the endpoint do not run, and the client gets that HTTP error.

**Q4. Can sub-dependencies use request data?**

**A.** Yes. Each dependency can declare its own path/query/header/body parameters and `Request`. They all show up in the OpenAPI docs.

**Q5. How do you override one link of a chain in a test?**

**A.** `app.dependency_overrides[get_db] = fake_db`. Everything above it uses the fake automatically.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()
log = []

def root():
    log.append("root")
    return 1

def left(r: int = Depends(root)):
    log.append("left")
    return r + 1

def right(r: int = Depends(root)):
    log.append("right")
    return r + 2

@app.get("/")
def top(l: int = Depends(left), r: int = Depends(right)):
    return l + r

c = TestClient(app)
print(c.get("/").json(), log)
```

**A.**

```
5 ['root', 'left', 'right']
```
This is a diamond. `root` is shared and runs once (cached), `left` returns 2 and `right` returns 3, so the sum is 5. Dependencies run in the order they are declared in the signature after their own sub-dependencies.

## [314. Dependencies with yield](../../python-notes/11-fastapi/314-dependencies-with-yield.md)

**Q1. When does the code after `yield` run?**

**A.** After the endpoint function has finished (success or error). In current FastAPI versions (0.118+) the exit code runs after the response has been sent to the client, so slow cleanup does not delay the response. In 0.106 to 0.117 it ran before the response was sent. Check the docs for your version.

**Q2. Can I raise `HTTPException` in the cleanup part?**

**A.** Do not rely on it. After the response is sent the status is already decided. Raise HTTP errors in the setup part or the endpoint, and keep cleanup quiet (log errors instead).

**Q3. What happens if the endpoint raises?**

**A.** The exception is thrown into the generator at the `yield` line, so `try/except/finally` around it sees it. Re-raise after rollback so the error still reaches the client.

**Q4. Sync or async generator?**

**A.** Both are supported. Sync generators run in a thread pool; async ones run on the event loop, so use async for async drivers (asyncpg, httpx.AsyncClient).

**Q5. Is `yield` dependency the same as `contextmanager`?**

**A.** FastAPI wraps your generator in a context manager internally. You can also write a `@contextmanager` and use it inside the generator with a `with` block, as in the Advanced example.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()
log = []

def a():
    log.append("a start")
    yield 1
    log.append("a end")

def b(x: int = Depends(a)):
    log.append("b start")
    yield x + 1
    log.append("b end")

@app.get("/")
def route(y: int = Depends(b)):
    log.append("route")
    return y

c = TestClient(app)
print(c.get("/").json())
print(log)
```

**A.**

```
2
['a start', 'b start', 'route', 'b end', 'a end']
```
Setup runs from the root outward (a, then b), then the endpoint, then cleanup runs in reverse (b, then a), like nested `with` blocks, because `b` depends on `a` and must finish with `a` still alive.

## [315. OAuth2 in FastAPI](../../python-notes/11-fastapi/315-oauth2-in-fastapi.md)

**Q1. What is the OAuth2 password flow and when should you avoid it?**

**A.** The client sends the user's username and password directly to your API to get a token. It is fine for your own first-party app, but not for third-party apps (they should use authorization code flow so they never see passwords). The OAuth 2.1 draft removes it.

**Q2. What does `tokenUrl` do?**

**A.** It is only metadata for OpenAPI/Swagger so the Authorize dialog knows where to POST the login. FastAPI does not create that endpoint for you.

**Q3. Why must login be a form, not JSON?**

**A.** The OAuth2 spec defines `application/x-www-form-urlencoded` with fields `username`, `password`, optional `scope`. `OAuth2PasswordRequestForm` follows it, so generic OAuth2 clients work.

**Q4. 401 vs 403 in OAuth2?**

**A.** 401 means missing or invalid token (include `WWW-Authenticate: Bearer`). 403 means the token is valid but lacks permission (scope or role).

**Q5. What are scopes?**

**A.** Permission strings stored in the token (`orders:read`). Endpoints declare required scopes with `Security(dep, scopes=[...])`, and `SecurityScopes` lets the dependency check them.

**Q. Tricky interview question**

**Q**: What status codes come out?

```python
from fastapi import Depends, FastAPI
from fastapi.security import OAuth2PasswordBearer
from fastapi.testclient import TestClient

app = FastAPI()
oauth2 = OAuth2PasswordBearer(tokenUrl="token")

@app.get("/p")
def p(t: str = Depends(oauth2)):
    return {"t": t}

c = TestClient(app)
print(c.get("/p").status_code)
print(c.get("/p", headers={"Authorization": "Bearer"}).status_code)
print(c.get("/p", headers={"Authorization": "bearer xyz"}).status_code)
print(c.get("/p", headers={"Authorization": "Bearer xyz"}).status_code)
```

**A.**

```
401
200
200
200
```
No header gives 401 "Not authenticated". A header that is just `Bearer` gives 200 in the tested version (FastAPI 0.162): the extractor returns an empty string as the token. So your own verification must reject empty tokens. The scheme name is case-insensitive (`bearer` works), and any non-empty token passes this dependency because verification is not its job. A wrong scheme like `Basic abc` gives 401. (Edge-case behaviour may differ between FastAPI versions.)

## [316. JWT Auth in FastAPI](../../python-notes/11-fastapi/316-jwt-auth-in-fastapi.md)

**Q1. Is a JWT encrypted?**

**A.** No. A normal JWT (JWS) is only signed: anyone can read the payload, but nobody can change it without breaking the signature. Never store secrets in it. Encrypted tokens (JWE) are a different format.

**Q2. HS256 vs RS256?**

**A.** HS256 uses one shared secret for signing and verifying (simple, single service). RS256 uses a private key to sign and a public key to verify (other services can verify without being able to create tokens). Use RS256 or ES256 across many services or when using an identity provider.

**Q3. How do you log a user out or revoke a JWT?**

**A.** JWTs are stateless, so you cannot "delete" one. Use short expiry plus refresh tokens that you can revoke, or keep a blocklist (by `jti`) in Redis until the token expires, or rotate the signing key to kill all tokens.

**Q4. Where should the client store it?**

**A.** In memory, or an `HttpOnly; Secure; SameSite` cookie. `localStorage` is readable by any injected script (XSS). With cookies, add CSRF protection.

**Q5. What is the `alg: none` attack?**

**A.** A forged token with header `alg: none` and no signature. A naive library trusting the header accepts it. Always pass an explicit `algorithms=[...]` list to `decode`, as the example shows.

**Q. Tricky interview question**

**Q**: What does this print?

```python
import time
import jwt

t = jwt.encode({"sub": "a", "exp": int(time.time()) + 60}, "k" * 32, algorithm="HS256")
h, p, s = t.split(".")
print(jwt.decode(t, "k" * 32, algorithms=["HS256"])["sub"])
print(jwt.decode(t, options={"verify_signature": False})["sub"])
try:
    jwt.decode(t, "other" * 8, algorithms=["HS256"])
except jwt.InvalidTokenError as e:
    print(type(e).__name__)
print(len(t.split(".")), h[:2])
```

**A.**

```
a
a
InvalidSignatureError
3 ey
```
Verification needs the correct key, but anyone can read the payload without a key, because a JWT is signed, not encrypted. The header and payload are base64url JSON, and JSON starting with `{"` encodes to `ey`, so JWTs usually begin with `ey`.

## [317. API Key Auth in FastAPI](../../python-notes/11-fastapi/317-api-key-auth-in-fastapi.md)

**Q1. API key vs JWT?**

**A.** An API key identifies an application, is long-lived and is looked up on every request (easy to revoke). A JWT identifies a user session, is short-lived and is verified by signature without a lookup. Use keys for server-to-server and public developer APIs, JWTs for user login.

**Q2. How should keys be stored?**

**A.** Generate with `secrets.token_urlsafe`, show once, store only a hash (SHA-256 is enough for high-entropy random keys; passwords need bcrypt/argon2/scrypt). Keep a short prefix visible (`sk_live_ab12`) to help users identify keys.

**Q3. Where should the key be sent?**

**A.** In a header (`X-API-Key` or `Authorization: Bearer`) over HTTPS. Not in query strings, because URLs are logged.

**Q4. What does `auto_error` do?**

**A.** `True` (default) makes the extractor raise automatically when the key is missing. `False` returns `None` so you can customize the error or allow several auth methods (key or JWT).

**Q5. How do you rotate keys without downtime?**

**A.** Allow two active keys per client during an overlap period, then deactivate the old one. Track `last_used_at` to see whether clients switched.

**Q. Tricky interview question**

**Q**: What does this print?

```python
from fastapi import Depends, FastAPI
from fastapi.security import APIKeyHeader
from fastapi.testclient import TestClient

app = FastAPI()
h = APIKeyHeader(name="X-Key", auto_error=False)

@app.get("/a")
def a(k: str | None = Depends(h)):
    return {"k": k}

c = TestClient(app)
print(c.get("/a").json())
print(c.get("/a", headers={"x-key": "v"}).json())
print(c.get("/a", headers={"X-Key": ""}).json())
```

**A.**

```
{'k': None}
{'k': 'v'}
{'k': None}
```
With `auto_error=False` the extractor never fails: no header gives `None`, so YOUR code must handle `None`. Header names are case-insensitive. An empty header value also becomes `None` in the tested version (FastAPI 0.162, behaviour can differ between versions), so still write `if not key` rather than only `is None`.

## [318. Middleware in FastAPI](../../python-notes/11-fastapi/318-middleware-in-fastapi.md)

**Q1. Middleware vs dependency?**

**A.** Middleware wraps every request (including 404s and static files) and sees only the raw request/response. Dependencies run per route, can use typed parameters, show in OpenAPI and can be overridden in tests. Use middleware for global concerns (CORS, timing, request ids), dependencies for auth and per-route logic.

**Q2. What is `call_next`?**

**A.** A function that passes the request to the next layer (and finally the route) and returns the response. Everything before the `await` is the request phase, everything after is the response phase.

**Q3. What are the downsides of `@app.middleware("http")`?**

**A.** It uses `BaseHTTPMiddleware`, which adds overhead, can break `contextvars` propagation from endpoints to the middleware, and interacts badly with some streaming and background tasks. For hot paths use a pure ASGI middleware.

**Q4. How does CORS middleware work?**

**A.** It answers preflight `OPTIONS` requests and adds `Access-Control-Allow-*` headers to responses for allowed origins. Browsers enforce CORS, tools like curl ignore it. With `allow_credentials=True` you must list exact origins (not `*`).

**Q5. Can middleware read the request body?**

**A.** Yes, but reading `await request.body()` in `BaseHTTPMiddleware` has historically caused trouble because the stream can be consumed once; prefer a pure ASGI middleware that replays the body, or avoid reading bodies in middleware.

**Q. Tricky interview question**

**Q**: What is printed?

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()
log = []

@app.middleware("http")
async def a(request, call_next):
    log.append("a-in")
    r = await call_next(request)
    log.append("a-out")
    return r

@app.middleware("http")
async def b(request, call_next):
    log.append("b-in")
    r = await call_next(request)
    log.append("b-out")
    return r

@app.get("/")
def root():
    log.append("route")
    return {}

TestClient(app).get("/")
print(log)
```

**A.**

```
['b-in', 'a-in', 'route', 'a-out', 'b-out']
```
Middleware added later wraps the earlier ones, so `b` (added last) is outermost and runs first on the way in and last on the way out. The order is the reverse of the order in the file.

## [319. CORS in FastAPI](../../python-notes/11-fastapi/319-cors-in-fastapi.md)

**Q1. Why do I see a CORS error but the server log shows 200?**

**A.** The server did answer. The browser blocked JavaScript from reading the response because `Access-Control-Allow-Origin` was missing or did not match. Fix the server's allowed origins.

**Q2. What is a preflight request?**

**A.** An automatic `OPTIONS` request the browser sends before non-simple requests (JSON body, custom headers, PUT/DELETE) asking permission. `max_age` lets the browser cache the answer.

**Q3. Can I use `*` for origins?**

**A.** Yes for public APIs without cookies. Not with credentials; list explicit origins instead (or use `allow_origin_regex` for subdomains).

**Q4. Does CORS stop CSRF or API abuse?**

**A.** No. CORS only controls what browser JS can read. Use auth tokens, SameSite cookies and CSRF protection.

**Q5. Where do I add CORSMiddleware relative to other middleware?**

**A.** Make it the outermost (added last) so error responses and early returns still carry CORS headers.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True)

@app.get("/")
def root():
    return {}

c = TestClient(app)
print(c.get("/", headers={"Origin": "http://a.com"}).headers.get("access-control-allow-origin"))
print(c.get("/", headers={"Origin": "http://a.com", "Cookie": "sid=1"}).headers.get("access-control-allow-origin"))
print(c.get("/").headers.get("access-control-allow-origin"))
```

**A.**

```
http://a.com
http://a.com
None
```
With `allow_origins=["*"]` and `allow_credentials=True`, Starlette reflects the request's `Origin` back (because browsers reject a literal `*` with credentials). That means ANY website can make credentialed calls, which is a security hole. With no `Origin` header the request is not cross-origin, so no CORS header is added.

## [320. Background Tasks](../../python-notes/11-fastapi/320-background-tasks.md)

**Q1. When exactly does a background task run?**

**A.** After the response is sent (inside the same ASGI call). Tasks run in the order added.

**Q2. `def` vs `async def` task?**

**A.** `def` runs in a threadpool so blocking code is fine. `async def` runs on the event loop, so never block inside it.

**Q3. What if the server crashes?**

**A.** The task is lost. BackgroundTasks has no persistence or retries; use a queue for important work.

**Q4. BackgroundTasks vs Celery?**

**A.** BackgroundTasks: tiny, in-process, no infra. Celery/ARQ: separate workers, retries, scheduling, monitoring, survive restarts.

**Q5. Can a dependency add tasks?**

**A.** Yes. The same `BackgroundTasks` object is shared, so tasks from dependencies and the handler are merged and run in order.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import BackgroundTasks, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()
order = []

def job():
    order.append("job")

@app.get("/")
def root(bg: BackgroundTasks):
    bg.add_task(job)
    order.append("handler-end")
    return {"order": list(order)}

c = TestClient(app)
print(c.get("/").json())
print(order)
```

**A.**

```
{'order': ['handler-end']}
['handler-end', 'job']
```
The task is queued, not run, while the handler executes. The response body is built from `order` before `job` appended. After the response is sent the task runs, so the global list has both entries. (TestClient waits for background tasks, so the final print shows `job`.)

## [321. WebSockets in FastAPI](../../python-notes/11-fastapi/321-websockets-in-fastapi.md)

**Q1. WebSocket vs HTTP polling?**

**A.** Polling repeats requests and wastes bandwidth/latency. WebSocket keeps one connection, with messages both ways in real time.

**Q2. WebSocket vs SSE?**

**A.** SSE is one-way (server to client) over plain HTTP with auto-reconnect. WebSocket is two-way and binary-capable. Pick SSE if only the server talks.

**Q3. How do you authenticate a WebSocket?**

**A.** Browsers cannot set custom headers. Send a short-lived token in the query string, a cookie, or the first message, and verify before `accept()` (raise `WebSocketException`).

**Q4. How do you scale to many servers?**

**A.** Each process knows only its own sockets. Use Redis pub/sub (or a broker) so a message published on one worker is delivered to clients on all workers.

**Q5. What happens when the client disconnects?**

**A.** `receive_*` raises `WebSocketDisconnect` (`iter_text()` just ends). Catch it and clean up.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import FastAPI, WebSocket
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

app = FastAPI()

@app.websocket("/ws")
async def ws(websocket: WebSocket):
    await websocket.send_text("hi")

c = TestClient(app)
try:
    with c.websocket_connect("/ws") as conn:
        print(conn.receive_text())
except Exception as e:
    print(type(e).__name__, e)
```

**A.**

```
RuntimeError Expected ASGI message "websocket.accept", "websocket.close" or "websocket.http.response.start", but got 'websocket.send'
```
Sending before `accept()` breaks the protocol, so Starlette raises `RuntimeError` complaining it expected accept/close. The handshake is not complete until you call `await websocket.accept()`.

## [322. Server-Sent Events](../../python-notes/11-fastapi/322-server-sent-events.md)

**Q1. SSE vs WebSocket?**

**A.** SSE: one-way, plain HTTP, auto-reconnect, text only. WebSocket: two-way, binary, manual reconnect. Use SSE for notifications/progress/token streams.

**Q2. How does reconnection work?**

**A.** The browser reconnects automatically and sends `Last-Event-ID` with the last `id:` it saw. The server can resume from there.

**Q3. Can EventSource send POST or auth headers?**

**A.** No, only GET and cookies. Use query tokens, cookies, or `fetch()` with a stream reader instead.

**Q4. Why do my events arrive all at once?**

**A.** A proxy or gzip middleware is buffering. Disable buffering (`X-Accel-Buffering: no`) and avoid compressing the stream.

**Q5. Why is the media type `text/event-stream`?**

**A.** It tells the browser to parse the body as SSE frames and keep the connection open.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.testclient import TestClient

app = FastAPI()

def gen():
    yield "data: a\n"
    yield "data: b\n\n"

@app.get("/")
def root():
    return StreamingResponse(gen(), media_type="text/event-stream")

print(repr(TestClient(app).get("/").text))
```

**A.**

```
'data: a\ndata: b\n\n'
```
The first yield ends with one `\n`, so it is NOT a complete frame. A browser joins consecutive `data:` lines into a single event whose data is `a\nb`. Only a blank line (`\n\n`) dispatches the event.

## [323. Lifespan Events (startup + shutdown)](../../python-notes/11-fastapi/323-lifespan-events-startup-shutdown.md)

**Q1. What replaced `on_event('startup')`?**

**A.** The `lifespan` async context manager. Code before `yield` is startup, code after is shutdown.

**Q2. When does lifespan run under multiple workers?**

**A.** Once per worker process. If you run 4 Uvicorn workers you get 4 startups, so each opens its own pool.

**Q3. Why does my test not trigger startup?**

**A.** `TestClient` only runs lifespan inside a `with` block (or use `async with LifespanManager` for httpx).

**Q4. Where do I keep the shared objects?**

**A.** On `app.state` or by yielding a dict, which becomes `request.state` for each request.

**Q5. What if startup raises?**

**A.** The server exits with the error, so a broken DB config is caught at deploy time instead of on the first user request.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.testclient import TestClient

state = {}

@asynccontextmanager
async def lifespan(app):
    state["db"] = "connected"
    yield
    state.clear()

app = FastAPI(lifespan=lifespan)

@app.get("/")
def root():
    return state

c = TestClient(app)
print(c.get("/").json())
with TestClient(app) as c2:
    print(c2.get("/").json())
print(state)
```

**A.**

```
{}
{'db': 'connected'}
{}
```
`TestClient(app)` without `with` never runs lifespan, so the first call sees an empty dict. Inside `with TestClient(app)`, startup ran (`db` set). On leaving the block, shutdown ran and `state.clear()` emptied it. With a real server (uvicorn) lifespan always runs.

## [324. Exception Handlers](../../python-notes/11-fastapi/324-exception-handlers.md)

**Q1. What is the default 422 format and how to change it?**

**A.** A `detail` list of errors with `loc`, `msg`, `type`. Override with `@app.exception_handler(RequestValidationError)`.

**Q2. Which handler wins when several match?**

**A.** The one registered for the most specific class in the exception's MRO; subclasses beat parents.

**Q3. How do I handle ALL unexpected errors?**

**A.** `@app.exception_handler(Exception)`. It acts as the 500 handler, outside the normal exception middleware, so log and return a safe body.

**Q4. HTTPException vs custom exception + handler?**

**A.** HTTPException is quick for web-layer errors. Custom domain exceptions keep services HTTP-free and map to status codes in one handler.

**Q5. Why is my handler not reached in tests?**

**A.** `TestClient` re-raises server exceptions by default. Use `TestClient(app, raise_server_exceptions=False)`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

app = FastAPI()

@app.exception_handler(HTTPException)
async def h(request, exc):
    return JSONResponse({"custom": exc.detail}, status_code=exc.status_code)

@app.get("/a")
def a():
    raise HTTPException(404, "from fastapi")

c = TestClient(app)
print(c.get("/a").json())
print(c.get("/missing").json())
```

**A.**

```
{'custom': 'from fastapi'}
{'detail': 'Not Found'}
```
The handler was registered for `fastapi.HTTPException`. The unknown route `/missing` raises Starlette's base `HTTPException`, which is NOT a subclass of FastAPI's, so the default handler answers. Register for `starlette.exceptions.HTTPException` to catch both.

## [325. Custom Exceptions](../../python-notes/11-fastapi/325-custom-exceptions.md)

**Q1. Why not raise HTTPException everywhere?**

**A.** It couples business code to HTTP. Domain exceptions are reusable in jobs/CLI and tested without a web client.

**Q2. Where do I define status codes?**

**A.** As class attributes on the exception (or in the handler's mapping), so there is one source of truth.

**Q3. Does a handler for the base class catch subclasses?**

**A.** Yes, unless a more specific subclass handler exists, which then takes priority.

**Q4. Should exceptions carry data?**

**A.** Yes, store fields (ids, amounts) as attributes so handlers and logs can use them, instead of parsing message strings.

**Q5. Subclass `Exception` or `BaseException`?**

**A.** Always `Exception`. `BaseException` is for system exits and `KeyboardInterrupt`; catching it by mistake blocks shutdown.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

class AppError(Exception): ...
class NotFound(AppError): ...

app = FastAPI()

@app.exception_handler(AppError)
async def h1(request, exc):
    return JSONResponse({"h": "AppError"}, status_code=400)

@app.exception_handler(NotFound)
async def h2(request, exc):
    return JSONResponse({"h": "NotFound"}, status_code=404)

@app.get("/x")
def x():
    raise NotFound()

@app.get("/y")
def y():
    raise AppError()

c = TestClient(app)
print(c.get("/x").json(), c.get("/y").json())
```

**A.**

```
{'h': 'NotFound'} {'h': 'AppError'}
```
FastAPI/Starlette looks up handlers by walking the exception's class MRO and picks the first registered class. `NotFound` has its own handler so it wins; plain `AppError` falls to the parent handler. This is how you override one subclass while keeping a generic handler.

## [326. APIRouter — Complete](../../python-notes/11-fastapi/326-apirouter-complete.md)

**Q1. APIRouter vs mounting a sub-application?**

**A.** APIRouter shares the main app's OpenAPI, middleware and dependencies. `app.mount()` mounts a separate ASGI app with its own docs/middleware.

**Q2. What is the final path of a route?**

**A.** include_router prefix + router prefix + decorator path.

**Q3. Can routers have dependencies?**

**A.** Yes: `APIRouter(dependencies=[...])` or in `include_router`. They run for every route of the router.

**Q4. Can I nest routers?**

**A.** Yes: `parent.include_router(child)`. Prefixes and tags accumulate.

**Q5. Can the same router be included twice?**

**A.** Yes, with different prefixes (e.g. `/v1` and `/v2`); useful for versioning.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import APIRouter, FastAPI
from fastapi.testclient import TestClient

router = APIRouter()
app = FastAPI()
app.include_router(router)

@router.get("/late")
def late():
    return {"ok": True}

print(TestClient(app).get("/late").status_code)
```

**A.**

```
200
```
In this FastAPI version (0.162, verified) routes added to a router AFTER `include_router` are still served, because included routers are resolved lazily. In older versions `include_router` copied the routes at call time, so this gave 404. Do not rely on it: always define routes before including the router.

## [327. Router Organization](../../python-notes/11-fastapi/327-router-organization.md)

**Q1. Type-based or domain-based layout?**

**A.** Type-based (`routers/`, `models/`) is quick for small apps. Domain-based (`users/`, `orders/` each with all layers) scales better for teams because changes stay in one folder.

**Q2. What belongs in main.py?**

**A.** App creation, lifespan, middleware, exception handlers and `include_router`. No business logic.

**Q3. Why do circular imports happen?**

**A.** Two modules import each other, often routers sharing helpers. Fix by moving shared code to a lower layer (`core/`, `services/`) that imports nothing from routers.

**Q4. How do I version the API?**

**A.** Create `api/v1/router.py` and `api/v2/router.py` assemblers and include each with a prefix.

**Q5. Where do I run uvicorn from?**

**A.** The directory that contains the `app` package so `app.main:app` resolves; this also makes absolute imports work in tests.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import APIRouter, FastAPI
from fastapi.testclient import TestClient

router = APIRouter(prefix="/users")

@router.get("/")
def r():
    return 1

app = FastAPI()
app.include_router(router, prefix="/users")
c = TestClient(app)
print(c.get("/users/").status_code, c.get("/users/users/").status_code)
```

**A.**

```
404 200
```
The router has `prefix='/users'` and `include_router(..., prefix='/users')` is applied again, so the real path is `/users/users/`. `/users/` does not exist (404) and `/users/users/` does (200).

## [328. Tags + Metadata](../../python-notes/11-fastapi/328-tags-and-metadata.md)

**Q1. What do tags do?**

**A.** They group endpoints in Swagger/ReDoc and are used by SDK generators to organize clients.

**Q2. How do I control tag order/descriptions?**

**A.** Pass `openapi_tags=[{...}]` to `FastAPI`; the list order sets the display order.

**Q3. What is operationId and why care?**

**A.** A unique id per operation. Generators use it for method names. Default is like `read_item_items__id__get`; override with `operation_id=` or `generate_unique_id_function`.

**Q4. How to mark a route deprecated?**

**A.** `@app.get('/x', deprecated=True)`. It stays callable but is struck through in docs.

**Q5. How do I hide an endpoint from docs?**

**A.** `include_in_schema=False`. It is still reachable, so it is not a security feature.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import APIRouter, FastAPI

router = APIRouter(tags=["router-tag"])

@router.get("/x", tags=["route-tag"])
def x():
    return 1

app = FastAPI()
app.include_router(router, tags=["include-tag"])
print(app.openapi()["paths"]["/x"]["get"]["tags"])
```

**A.**

```
['include-tag', 'router-tag', 'route-tag']
```
Tags are merged, not replaced. The order is: tags passed to `include_router` first, then the router's own tags, then the route's tags. Swagger will show the endpoint under all three groups.

## [329. OpenAPI + Swagger Docs](../../python-notes/11-fastapi/329-openapi-swagger-docs.md)

**Q1. What is the difference between OpenAPI and Swagger?**

**A.** OpenAPI is the specification (formerly called Swagger spec). Swagger UI is one tool that renders it; ReDoc is another.

**Q2. How does FastAPI know my types?**

**A.** It reads function signatures/annotations and Pydantic models, and converts them to JSON Schema inside the OpenAPI document.

**Q3. How do I hide docs in production?**

**A.** Set `docs_url=None, redoc_url=None, openapi_url=None` based on an environment variable, or protect them with authentication.

**Q4. How can I customize the schema?**

**A.** Use `responses`, `Field(examples=...)`, `json_schema_extra`, or override `app.openapi` to edit the dict (cache it).

**Q5. How do I generate a client?**

**A.** Download `/openapi.json` and run a generator such as openapi-generator or openapi-typescript; set unique operation ids first.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI(docs_url=None, redoc_url=None)
c = TestClient(app)
print(c.get("/docs").status_code, c.get("/openapi.json").status_code)
app2 = FastAPI(openapi_url=None)
c2 = TestClient(app2)
print(c2.get("/docs").status_code, c2.get("/openapi.json").status_code)
```

**A.**

```
404 200
404 404
```
`docs_url=None` and `redoc_url=None` remove only the UI pages; `/openapi.json` remains. `openapi_url=None` removes the schema, and since the UI pages need the schema they are not added either, so `/docs` also gives 404.

## [330. Async in FastAPI](../../python-notes/11-fastapi/330-async-in-fastapi.md)

**Q1. When should I use `async def` vs `def`?**

**A.** `async def` if every I/O call inside is awaited (async libraries). `def` if you use blocking libraries. When unsure, `def` is the safe default.

**Q2. What happens if I block inside `async def`?**

**A.** The single event-loop thread is busy, so no other request on that worker makes progress; latency spikes for everyone.

**Q3. Is `def` slower than `async def`?**

**A.** There is thread overhead, but for blocking code it is the correct tool. The threadpool defaults to 40 threads, so heavy blocking traffic can exhaust it.

**Q4. How do I call blocking code from async code?**

**A.** `await asyncio.to_thread(fn, *args)` or `await run_in_threadpool(fn, *args)` (from `fastapi.concurrency`).

**Q5. Does async help CPU-bound work?**

**A.** No. It helps I/O waiting. For CPU work use `ProcessPoolExecutor`, Celery/ARQ workers or more Uvicorn/Gunicorn worker processes.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import asyncio, time, httpx
from fastapi import FastAPI

app = FastAPI()

@app.get("/a")
async def a():
    time.sleep(0.2)
    return 1

@app.get("/b")
def b():
    time.sleep(0.2)
    return 1

async def fire(p):
    t = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=t, base_url="http://t") as c:
        s = time.perf_counter()
        await asyncio.gather(*(c.get(p) for _ in range(3)))
        return round(time.perf_counter() - s, 1)

async def main():
    print(await fire("/a"), await fire("/b"))
asyncio.run(main())
```

**A.**

```
0.6 0.2
```
`/a` is `async def` with a blocking `time.sleep(0.2)`: the three requests run one after another on the loop, so about 0.6 s. `/b` is a plain `def`, so each request gets its own thread and the three sleeps overlap, about 0.2 s. (Timings are rounded and vary slightly per machine.)

## [331. Sync vs Async Routes](../../python-notes/11-fastapi/331-sync-vs-async-routes.md)

**Q1. What is the difference between `def` and `async def` routes in FastAPI?**

**A.** `def` routes run in an external thread pool so blocking is safe. `async def` routes run on the event loop thread, so they must not block. Both can serve many users, but in different ways.

**Q2. Is `async def` always faster?**

**A.** No. It only gives an advantage when the function awaits real non-blocking I/O. A CPU-bound or blocking function inside `async def` makes the app slower than a plain `def`.

**Q3. How big is the thread pool and can I change it?**

**A.** AnyIO's default limiter is 40 threads. You can change it with `anyio.to_thread.current_default_thread_limiter().total_tokens = 100` at startup. More threads cost memory and do not help CPU-bound work.

**Q4. How do I call a blocking function from an `async def` route?**

**A.** `await run_in_threadpool(func, *args)` (from `starlette.concurrency`) or `await asyncio.to_thread(func, *args)`. For CPU-heavy work use `ProcessPoolExecutor` or Celery.

**Q5. Do dependencies and background tasks follow the same rule?**

**A.** Yes. A `def` dependency or `BackgroundTasks` function runs in the thread pool; an `async def` one runs on the loop. Mixing them in one request is fine.

**Q. Tricky interview question**

```python
# What will happen when 2 users call /a at the same time?
import time
from fastapi import FastAPI
app = FastAPI()

@app.get("/a")
async def a() -> str:
    time.sleep(2)          # sync sleep inside async def
    return "A"

@app.get("/b")
def b() -> str:
    time.sleep(2)          # sync sleep inside def
    return "B"
```

**A.** Two simultaneous calls to `/a` take about 4 seconds in total, because `time.sleep` blocks the single event-loop thread and the second request cannot even start until the first finishes. Two simultaneous calls to `/b` take about 2 seconds, because each runs in its own thread from the pool. Worse, while `/a` sleeps, ALL other routes (even `/health`) are frozen. The fix for `/a` is `await asyncio.sleep(2)`.

## [332. Database with FastAPI (SQLAlchemy)](../../python-notes/11-fastapi/332-database-with-fastapi-sqlalchemy.md)

**Q1. Why use a dependency with `yield` for the database session?**

**A.** It gives each request its own Session and guarantees `close()` in `finally`, even on exceptions. The code is reusable across routes and replaceable in tests via `dependency_overrides`.

**Q2. Why must a SQLite database use `check_same_thread=False` with FastAPI?**

**A.** `def` routes run in thread-pool threads, and SQLite connections by default may only be used by the thread that created them. This flag allows sharing. It is not needed for PostgreSQL.

**Q3. What does `pool_pre_ping=True` do?**

**A.** Before handing out a pooled connection, SQLAlchemy sends a light "ping". Dead connections (DB restart, network idle timeout) are replaced instead of crashing a request.

**Q4. Should you use `Base.metadata.create_all` in production?**

**A.** No. It only creates missing tables and never alters existing ones. Use Alembic migrations so schema changes are versioned and reversible.

**Q5. Why separate Pydantic schemas from ORM models?**

**A.** ORM models describe tables; schemas describe what the API accepts and returns. Separating them avoids leaking fields like `password_hash` and lets the API change independently from the database.

**Q. Tricky interview question**

```python
# What does this print?
with Session(engine) as s:
    p = Product(name="Pen", price=10)
    s.add(p)
    print(p.id)          # (1)
    s.flush()
    print(p.id)          # (2)
    s.rollback()
    print(s.scalars(select(Product)).all())   # (3)
```

**A.** (1) prints `None`: the object is only staged, no INSERT has run. (2) After `flush()` the INSERT is sent inside the transaction and the database fills `id`, so it prints `1`. (3) `rollback()` undoes the flushed INSERT, so the table is empty and it prints `[]`. `flush` writes SQL but does not commit; `commit` = flush + COMMIT.

## [333. Alembic Migrations](../../python-notes/11-fastapi/333-alembic-migrations.md)

**Q1. What is the difference between `alembic upgrade head` and `alembic upgrade +1`?**

**A.** `head` applies all pending revisions up to the latest. `+1` applies exactly one revision forward. `downgrade -1` goes one back, `downgrade base` goes back to empty.

**Q2. What is `alembic stamp`?**

**A.** It writes a revision id into `alembic_version` without running any migration. Use it to adopt Alembic on a database that already has the schema (`alembic stamp head`).

**Q3. Why do we need `render_as_batch=True` for SQLite?**

**A.** SQLite supports only a few `ALTER TABLE` operations. Batch mode creates a new table, copies data, drops the old one and renames it. PostgreSQL and MySQL do not need it.

**Q4. How do you make migrations safe on a big production table?**

**A.** Add nullable columns first, backfill in small batches, then add constraints; create indexes with `CONCURRENTLY` on PostgreSQL (`postgresql_concurrently=True`, outside a transaction); and keep deploys backward-compatible (expand, then contract).

**Q5. Can Alembic generate SQL without touching the DB?**

**A.** Yes: `alembic upgrade head --sql` prints SQL ("offline mode"), useful when a DBA must review and run scripts.

**Q. Tricky interview question**

```python
# Two developers create migrations on separate branches, both with down_revision = "abc1".
# After merging, what happens on "alembic upgrade head"?
```

**A.** There are now two heads (a branched history). Alembic refuses with `Multiple head revisions are present for given argument 'head'`. Fix it with `alembic merge heads -m "merge"`, which creates an empty merge revision having both as parents, or by rebasing one migration's `down_revision`. `alembic heads` lists them. This is why migrations should be reviewed in the pull request and CI should run `alembic heads` to check there is exactly one.

## [334. SQLAlchemy — Complete Guide](../../python-notes/11-fastapi/334-sqlalchemy-complete-guide.md)

**Q1. What is the Session's identity map?**

**A.** A per-session cache keyed by (class, primary key). Loading the same row twice in one session returns the same Python object. It enables change tracking and avoids duplicate objects.

**Q2. Difference between `flush()` and `commit()`?**

**A.** `flush()` sends pending SQL to the database inside the current transaction (ids get filled) but can still be rolled back. `commit()` flushes and then commits the transaction, making it permanent.

**Q3. Lazy vs eager loading?**

**A.** Lazy (default) loads related rows on first attribute access, one query each. Eager strategies (`selectinload`, `joinedload`, `subqueryload`) load them up front. Choose eager to avoid N+1.

**Q4. `session.get()` vs `select(...).where(id==...)`?**

**A.** `session.get(Model, pk)` checks the identity map first and may skip the query entirely; a `select` always hits the database.

**Q5. How do you prevent lost updates when two requests edit the same row?**

**A.** Use pessimistic locking with `select(...).with_for_update()`, or optimistic locking with a version column (`__mapper_args__ = {"version_id_col": version}`), which raises `StaleDataError` on conflict.

**Q. Tricky interview question**

```python
# How many SQL queries run here?  (Author has 100 rows, each with posts)
with Session(engine) as s:
    for a in s.scalars(select(Author)):
        print(len(a.posts))
```

**A.** 101 queries: one `SELECT` for authors, then one lazy-load `SELECT` per author when `a.posts` is first accessed (the N+1 problem). With `.options(selectinload(Author.posts))` it becomes 2 queries; with `joinedload` it is 1 query with a JOIN (but rows multiply, so prefer `selectinload` for collections). Turn on `create_engine(..., echo=True)` to count them.

## [335. SQLAlchemy ORM vs Core](../../python-notes/11-fastapi/335-sqlalchemy-orm-vs-core.md)

**Q1. What are the two layers of SQLAlchemy?**

**A.** Core (engine, connection, Table, SQL expression language, returns Rows) and ORM (mapped classes, Session, identity map, relationships). The ORM is built on Core.

**Q2. When would you choose Core over the ORM?**

**A.** Bulk inserts/updates, complex reporting queries, ETL jobs, or when you do not need object tracking. It avoids per-object overhead (about 18x faster for 20,000 inserts in our test).

**Q3. Can you use both together?**

**A.** Yes. You can run Core statements through `session.execute()`, use `session.connection()` to get the Core connection, and map classes onto Core `Table`s with `__table__`.

**Q4. What does `Session.execute(select(Model))` return vs `scalars()`?**

**A.** `execute` returns `Row` objects (a 1-tuple containing the model); `scalars()` unwraps the first column so you get model instances directly. Use `scalars()` for single-entity ORM queries.

**Q5. Why is the ORM slower?**

**A.** For each row it builds instances, registers them in the identity map, sets up change tracking and (on insert) often fetches generated primary keys one by one. Core and "insertmanyvalues" batching skip that.

**Q. Tricky interview question**

```python
# Will this UPDATE be seen by the ORM object without refresh?
with Session(engine) as s:
    it = s.get(Item, 1)            # it.qty == 5 now
    s.execute(update(Item).where(Item.id == 1).values(qty=99))
    print(it.qty)
```

**A.** In SQLAlchemy 2.0 the ORM-enabled `update()` run through the Session uses `synchronize_session="auto"` by default, which tries to update matching objects already in the session ("evaluate" strategy), then falls back to "fetch". So here it usually prints `99`. With a Core `conn.execute(update(items)...)` on a separate connection, the object is NOT touched and still shows 5 until you `s.refresh(it)` or `s.expire(it)`. Moral: Core statements bypass the identity map unless you run them through the Session.

## [336. SQLAlchemy 2.0 Changes](../../python-notes/11-fastapi/336-sqlalchemy-2-0-changes.md)

**Q1. What were the biggest changes in SQLAlchemy 2.0?**

**A.** Unified `select()` query style, typed declarative mapping (`DeclarativeBase`, `Mapped`, `mapped_column`), no autocommit (explicit commit), removal of `engine.execute()` and bound metadata, and first-class async support.

**Q2. Is `session.query()` removed?**

**A.** No. It still works as "legacy" and gets no new features. New code should use `select()` with `session.scalars()` or `session.execute()`.

**Q3. How is nullability decided in 2.0 declarative?**

**A.** From the annotation: `Mapped[int]` is NOT NULL, `Mapped[int | None]` or `Optional[int]` is nullable. An explicit `nullable=` argument overrides it.

**Q4. What does `Session.scalars()` do?**

**A.** It executes a statement and returns a `ScalarResult` containing the first column of each row, usually ORM instances. Shortcut for `session.execute(stmt).scalars()`.

**Q5. Why did they remove autocommit?**

**A.** Implicit commits made it unclear what was saved and when. "Explicit is better than implicit": every write now needs `commit()`, which matches DBAPI semantics and makes transaction bugs visible.

**Q. Tricky interview question**

```python
# What is the nullable value of each column?
class A(Base):
    __tablename__ = "a"
    id: Mapped[int] = mapped_column(primary_key=True)
    x: Mapped[int]
    y: Mapped[int | None]
    z: Mapped[int] = mapped_column(nullable=True)
```

**A.** `x` is NOT NULL (non-Optional annotation). `y` is nullable (`| None` makes it Optional). `z` is nullable too because the explicit `nullable=True` overrides the annotation, but the type hint still claims `int`, so a type checker will wrongly think it is never `None`. Best practice: let the annotation drive nullability and avoid contradicting it.

## [337. Async SQLAlchemy](../../python-notes/11-fastapi/337-async-sqlalchemy.md)

**Q1. Why is `greenlet` needed?**

**A.** SQLAlchemy reuses its sync code internally by running it inside a greenlet that can "suspend" when the async driver awaits. This is how `await session.execute()` works without rewriting the whole library.

**Q2. Why `expire_on_commit=False`?**

**A.** By default, commit marks all attributes expired so the next access reloads from the database. In async, that reload is an implicit lazy IO call and fails. Disabling expiry keeps loaded values readable after commit.

**Q3. Can one AsyncSession be shared by concurrent tasks (`asyncio.gather`)?**

**A.** No. A session represents one transaction on one connection; concurrent use causes errors. Give each task its own session, or run queries sequentially.

**Q4. How do you run sync-only things like `create_all` on an async engine?**

**A.** `async with engine.begin() as conn: await conn.run_sync(Base.metadata.create_all)`. `run_sync` executes a sync function with a sync-style connection.

**Q5. When is async SQLAlchemy NOT worth it?**

**A.** Low-traffic internal tools, CPU-heavy code, or teams that rely on sync-only libraries. Sync `def` routes with a thread pool are simpler, and with a 40-thread pool they handle quite a lot.

**Q. Tricky interview question**

```python
# Why does this code raise in async SQLAlchemy?
async def handler(session: AsyncSession) -> int:
    team = await session.get(Team, 1)
    return len(team.members)
```

**A.** `team.members` is a lazy-loaded relationship. Accessing it makes SQLAlchemy run SQL implicitly, which needs `await`, but a normal attribute access cannot be awaited. SQLAlchemy raises `sqlalchemy.exc.MissingGreenlet: greenlet_spawn has not been called; can't call await_() here`. Fix: load it in the query with `selectinload(Team.members)`, use `await team.awaitable_attrs.members`, or set `lazy="selectin"` on the relationship.

## [338. Tortoise ORM](../../python-notes/11-fastapi/338-tortoise-orm.md)

**Q1. How is Tortoise different from SQLAlchemy?**

**A.** Tortoise is smaller, async-only, with a Django-like API and no explicit sessions. SQLAlchemy has Core + ORM, supports sync and async, has a much larger ecosystem, and finer control, but a steeper learning curve.

**Q2. How do you do migrations in Tortoise?**

**A.** With Aerich (`aerich init`, `aerich init-db`, `aerich migrate`, `aerich upgrade`). It diffs the models against the last migration state and writes SQL migration files.

**Q3. What is `prefetch_related` vs `select_related`?**

**A.** `select_related` JOINs forward (FK/OneToOne) relations in the same query. `prefetch_related` runs one extra query per relation and attaches results, used for reverse and many-to-many relations.

**Q4. How do you do atomic operations?**

**A.** `async with in_transaction():` or the `@atomic()` decorator. If an exception escapes the block, the transaction rolls back.

**Q5. Can you do raw SQL?**

**A.** Yes: `from tortoise import connections; conn = connections.get("default"); await conn.execute_query_dict("SELECT ...")`.

**Q. Tricky interview question**

```python
# What does each line print?
q = Task.filter(done=False)           # (1)
print(type(q).__name__)
rows = await q                        # (2)
print(type(rows).__name__)
one = await Task.get(id=999)          # (3)
```

**A.** (1) `QuerySet`: building the query does not touch the database (lazy, like Django). (2) `list`: awaiting runs the SQL and returns a list of `Task` instances. (3) `Task.get()` raises `tortoise.exceptions.DoesNotExist` when nothing matches (and `MultipleObjectsReturned` if several do). Use `get_or_none()` if "missing" is a normal case.

## [339. Beanie (MongoDB ODM)](../../python-notes/11-fastapi/339-beanie-mongodb-odm.md)

**Q1. What is an ODM and how is it different from an ORM?**

**A.** ODM maps classes to documents (MongoDB) instead of table rows. There are no joins or fixed schema; relations are embedded documents or references (`Link`). The mapping idea is the same.

**Q2. Why does Beanie use Pydantic?**

**A.** Pydantic provides validation, type coercion, serialization and JSON schema for free, and FastAPI already uses Pydantic, so models are reusable across the DB and API layers.

**Q3. How do you handle relations in Beanie?**

**A.** Either embed sub-documents (best for data read together) or use `Link[OtherDoc]` references with `fetch_links=True`, which uses `$lookup`. Embedding avoids joins and is the MongoDB way.

**Q4. How do you create indexes?**

**A.** Use `Annotated[str, Indexed(unique=True)]` on fields, or `Settings.indexes = [...]` with `pymongo.IndexModel` for compound indexes. `init_beanie` creates them at startup.

**Q5. Do Mongo writes support transactions?**

**A.** Yes on replica sets or sharded clusters: `async with await client.start_session() as s: async with s.start_transaction(): await doc.insert(session=s)`. A standalone mongod does not support multi-document transactions.

**Q. Tricky interview question**

```python
# Will this work?  Customer has a unique index on email
await Customer(email="a@x.com", name="A", age=1).insert()
await Customer(email="a@x.com", name="B", age=2).insert()
```

**A.** The second insert raises `pymongo.errors.DuplicateKeyError`. Beanie created the unique index at `init_beanie` time, and MongoDB enforces it on the server. Important nuance: if `init_beanie` was never called, or if the index could not be built because duplicates already existed in the collection, the unique rule is not enforced. Always handle `DuplicateKeyError` and return a 409.

## [340. Redis with FastAPI](../../python-notes/11-fastapi/340-redis-with-fastapi.md)

**Q1. What is cache-aside?**

**A.** The app checks the cache first; on a miss it loads from the database and stores the result in the cache with a TTL. Writes update the database and delete (or update) the cache key.

**Q2. Why is Redis fast?**

**A.** Data lives in RAM, it uses efficient data structures, and its command execution is single-threaded (no locks), plus pipelining reduces round trips. Typical latency is well under a millisecond.

**Q3. What is a cache stampede and how do you avoid it?**

**A.** When a hot key expires, many requests miss at once and hammer the database. Mitigate with locking (`SET NX`) so one request rebuilds, jittered/randomized TTLs, or serving stale data while refreshing in the background.

**Q4. What are persistence options in Redis?**

**A.** RDB snapshots and AOF (append-only file); both can be combined. For a pure cache you may disable persistence. Redis is not a replacement for your primary database.

**Q5. How do you handle Redis being down?**

**A.** Treat the cache as optional: catch `redis.exceptions.ConnectionError`, fall back to the database, and log a warning. Rate limiters decide between fail-open (allow) and fail-closed (reject).

**Q. Tricky interview question**

```python
# Rate limiter: INCR then EXPIRE in two calls. What can go wrong?
count = await r.incr(key)
if count == 1:
    await r.expire(key, 60)
```

**A.** If the process crashes (or the connection drops) between `INCR` and `EXPIRE`, the key is created without a TTL and the counter never resets, so that client is blocked forever. Fix: do both atomically with a pipeline/transaction (`async with r.pipeline(transaction=True) as p: p.incr(key); p.expire(key, 60, nx=True); await p.execute()`) or a small Lua script. Another gotcha: with a fixed window, a user can send 3 requests at 0:59 and 3 more at 1:01, which is 6 in two seconds; use a sliding window (sorted set) if that matters.

## [341. Celery with FastAPI](../../python-notes/11-fastapi/341-celery-with-fastapi.md)

**Q1. What are the Celery components?**

**A.** Producer (your FastAPI app), broker (Redis/RabbitMQ, holds messages), worker (executes tasks), result backend (stores results/state), and optionally Beat (periodic scheduler) and Flower (monitoring UI).

**Q2. Celery vs FastAPI `BackgroundTasks`?**

**A.** `BackgroundTasks` runs in the web process after the response: simple, but no persistence, retries, scheduling or separate scaling. Celery is a separate, durable, scalable system for heavy or critical work.

**Q3. Why does Celery not natively support `async def` tasks?**

**A.** Celery workers use prefork/threads and run normal functions. Calling async code needs `asyncio.run()` inside the task or a library like ARQ/Dramatiq-async; do not share FastAPI's event loop with workers. (Celery's task functions themselves are sync.)

**Q4. How do you make tasks reliable?**

**A.** Idempotent tasks, `autoretry_for` + `retry_backoff`, `acks_late=True`, time limits (`soft_time_limit`), dead-letter handling, and monitoring with Flower or Sentry.

**Q5. Which broker should I choose?**

**A.** Redis is simple and good enough for most apps, but can lose messages in some failure modes. RabbitMQ gives stronger delivery guarantees, routing and priorities. Both are widely used.

**Q. Tricky interview question**

```python
# Why might this task run twice, and what does "acks_late" change?
@celery_app.task(acks_late=True)
def process(job_id: int) -> None: ...
```

**A.** By default Celery acknowledges a message when the worker receives it ("early ack"), so a crash mid-task loses the job (at-most-once). With `acks_late=True` the ack is sent after the task finishes, so a crashed worker's message goes back to the queue and another worker re-runs it (at-least-once). That means the task can run twice, so it must be idempotent. Celery therefore gives you at-least-once at best; exactly-once needs idempotent logic or deduplication.

## [342. FastAPI + Docker](../../python-notes/11-fastapi/342-fastapi-docker.md)

**Q1. What is the difference between an image and a container?**

**A.** An image is a read-only template (layers). A container is a running instance of an image with a thin writable layer. Many containers can run from one image.

**Q2. Why multi-stage builds?**

**A.** They keep build tools (compilers, headers) out of the final image, making it smaller and with fewer vulnerabilities. Copy only the artifacts (wheels, venv) into the runtime stage.

**Q3. How do containers talk to each other in compose?**

**A.** Compose creates a network, and each service name is a DNS hostname: the API connects to `db:5432` and `redis:6379`. `localhost` inside a container means that container itself, a classic bug.

**Q4. How many uvicorn/gunicorn workers per container?**

**A.** One worker per container if an orchestrator (Kubernetes, ECS) handles scaling; otherwise about the number of CPU cores (`--workers N` or `gunicorn -k uvicorn.workers.UvicornWorker`). Each worker is a separate process with its own memory and DB pool.

**Q5. How do you handle database data and secrets?**

**A.** Data lives in volumes (`pgdata`), not in the container's writable layer. Secrets come from environment variables, `env_file`, Docker/Kubernetes secrets, or a secret manager; never in the image or Git.

**Q. Tricky interview question**

```dockerfile
# Why does "docker stop" take 10 seconds and the app never shuts down gracefully?
CMD uvicorn app.main:app --host 0.0.0.0
```

**A.** This is the shell form of `CMD`. Docker runs it as `/bin/sh -c "uvicorn ..."`, so the shell is PID 1 and does not forward `SIGTERM` to uvicorn. After the timeout (10 s default) Docker sends `SIGKILL`, which kills the app abruptly (in-flight requests are lost, lifespan shutdown code never runs). Use the exec form `CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]` so uvicorn is PID 1 and handles `SIGTERM` for a graceful shutdown (or add `--init`/tini).

## [343. FastAPI Testing (TestClient)](../../python-notes/11-fastapi/343-fastapi-testing-testclient.md)

**Q1. Why is `TestClient` synchronous even for `async def` endpoints?**

**A.** It runs the ASGI app in a background event-loop thread (via anyio) and gives you a blocking API. For truly async tests, use `httpx.AsyncClient` with `ASGITransport` (topic 344).

**Q2. How do you replace a dependency in a test?**

**A.** `app.dependency_overrides[original_dep] = fake_dep`, then clear it afterwards.

**Q3. Why do I get a 422 in my test?**

**A.** Request data failed validation. Print `r.json()["detail"]`; each item shows `loc`, `msg` and `type` of the bad field.

**Q4. How do you test file upload or auth headers?**

**A.** `client.post("/up", files={"file": ("a.txt", b"data")})` and `client.get("/me", headers={"Authorization": "Bearer token"})`.

**Q5. What does `raise_server_exceptions=False` do?**

**A.** By default unhandled exceptions in your route are re-raised inside the test. With `False` you receive a real 500 response, like production.

**Q. Tricky interview question**

**Q**: What is printed?

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.testclient import TestClient

events = []

@asynccontextmanager
async def lifespan(app):
    events.append("start"); yield; events.append("stop")

app = FastAPI(lifespan=lifespan)

@app.get("/x")
def x(): return {}

c = TestClient(app); c.get("/x"); print(events)
with TestClient(app) as c: c.get("/x")
print(events)
```

**A.**

```
[]
['start', 'stop']
```
Without `with`, `TestClient` never runs the lifespan, so nothing is recorded. With `with`, startup runs on enter and shutdown on exit. (Verified by running.)

## [344. FastAPI Testing (httpx)](../../python-notes/11-fastapi/344-fastapi-testing-httpx.md)

**Q1. When do you choose `AsyncClient` over `TestClient`?**

**A.** When the test itself is async: async DB fixtures, shared event loop objects, or concurrency tests with `asyncio.gather`.

**Q2. Does `AsyncClient` start a real server?**

**A.** No. `ASGITransport` calls the ASGI app directly in memory.

**Q3. How do you mock a third-party API?**

**A.** Pass `httpx.MockTransport(handler)` to the client your code uses (inject the client with `Depends`), or use `respx`.

**Q4. How do you run lifespan in async tests?**

**A.** Use `asgi-lifespan`'s `LifespanManager(app)` around the client, because `ASGITransport` ignores lifespan.

**Q5. Can I test concurrency with it?**

**A.** Yes. `await asyncio.gather(*[c.get("/x") for _ in range(20)])` fires 20 overlapping requests, useful for race-condition tests.

**Q. Tricky interview question**

**Q**: What happens?

```python
import httpx
from fastapi import FastAPI
app = FastAPI()
try:
    httpx.AsyncClient(app=app)
except TypeError as e:
    print("TypeError", e)
```

**A.**

```
TypeError AsyncClient.__init__() got an unexpected keyword argument 'app'
```
`httpx` 0.28 removed the `app=` shortcut (deprecated since 0.27). Use `transport=ASGITransport(app=app)`. (Verified with httpx 0.28.1.)

## [345. FastAPI Best Practices](../../python-notes/11-fastapi/345-fastapi-best-practices.md)

**Q1. Why separate `UserIn` and `UserOut` schemas?**

**A.** Input has fields the client may set (password), output has fields you want to expose (id, name). Using one model leaks secrets or lets clients set read-only fields like `id`.

**Q2. `def` or `async def` for a route?**

**A.** `async def` when everything inside is awaitable (httpx, asyncpg, async SQLAlchemy). Plain `def` when you use blocking libraries; FastAPI runs it in a thread pool.

**Q3. Why use `lifespan` instead of `@app.on_event("startup")`?**

**A.** `on_event` is deprecated. `lifespan` keeps startup and shutdown together, so resources opened are guaranteed to be closed.

**Q4. How do you manage config safely?**

**A.** `pydantic-settings` reads env vars and `.env`, validates types, and `lru_cache` builds it once. Secrets come from the platform (Docker/Kubernetes secrets), never from git.

**Q5. How do you keep a big project maintainable?**

**A.** Feature routers, a service layer for business logic, repositories for DB access, dependencies for shared things, tests with `dependency_overrides` (see 346).

**Q. Tricky interview question**

**Q**: Five clients call each route at once. Each route waits 0.2 s. About how long does the batch take?

```python
@app.get("/blocking")
async def bad():
    time.sleep(0.2)
    return 1

@app.get("/sync")
def good():
    time.sleep(0.2)
    return 1

@app.get("/nb")
async def nb():
    await asyncio.sleep(0.2)
    return 1
```

**A.**

```
/blocking 1.0   (5 x 0.2 s, one after another, loop is blocked)
/sync     0.2   (thread pool, runs in parallel)
/nb       0.2   (event loop switches between tasks)
```
`async def` does not mean fast. If you block inside it, you block every request on that worker. (Measured by running; numbers are approximate.)

## [346. FastAPI Project Structure](../../python-notes/11-fastapi/346-fastapi-project-structure.md)

**Q1. Why keep `main.py` tiny?**

**A.** It should only build the app and include routers. Logic in `main.py` cannot be reused or tested in isolation.

**Q2. What goes in the service layer?**

**A.** Business rules (pricing, stock checks, workflows). It takes plain Python/Pydantic objects, not `Request`, so Celery jobs and tests can call it.

**Q3. Layer layout or feature layout?**

**A.** Layer layout is simple for small apps. Feature (domain) layout scales better because everything for payments sits in one folder.

**Q4. Where do Alembic migrations go?**

**A.** A top-level `migrations/` folder plus `alembic.ini`; `env.py` imports `Base.metadata` from `app.models` (topic 347).

**Q5. How do you avoid circular imports?**

**A.** Strict dependency direction, import types under `TYPE_CHECKING`, and keep shared schemas/constants in a low-level module.

**Q. Tricky interview question**

**Q**: What is printed?

```python
import os
from functools import lru_cache

@lru_cache
def get():
    return os.environ.get("MODE", "dev")

print(get())
os.environ["MODE"] = "prod"
print(get())
get.cache_clear()
print(get())
```

**A.**

```
dev
dev
prod
```
`lru_cache` stores the first result, so the changed env var is ignored until `cache_clear()`. This is exactly why settings tests need `get_settings.cache_clear()`. (Verified by running.)

## [347. FastAPI + Alembic + PostgreSQL](../../python-notes/11-fastapi/347-fastapi-alembic-postgresql.md)

**Q1. How does Alembic know which migrations are applied?**

**A.** It stores the current revision id in a one-row table `alembic_version` in your database, then walks the `down_revision` chain.

**Q2. What does `compare_type=True` do?**

**A.** Makes autogenerate detect changes of column types (e.g. `String(50)` to `String(100)`). Recent Alembic versions enable type comparison by default, but setting it explicitly documents intent.

**Q3. How do you run migrations in CI/CD safely?**

**A.** Run `alembic upgrade head` once per deploy (pre-deploy job or init container), keep migrations backward compatible so old and new app versions can both run during a rolling update, and take a backup before destructive changes.

**Q4. What is a "multiple heads" error?**

**A.** Two branches created migrations from the same parent. Fix with `alembic merge heads -m "merge"`, then `upgrade head`.

**Q5. Sync or async engine for Alembic?**

**A.** Migrations can use a normal sync driver even if the app is async (a common, simpler choice). Alembic also has an async template (`alembic init -t async`) that needs `greenlet`.

**Q. Tricky interview question**

**Q**: You run `alembic revision --autogenerate -m "noop"` when the models match the database exactly. What do you get?

**A.**

```python
def upgrade() -> None:
    pass
def downgrade() -> None:
    pass
```
Alembic still creates a revision file; the bodies are just `pass`. It is harmless but pollutes history, so delete it (or use `--autogenerate` only after changing a model). Verified by running. A related gotcha: if a model is not imported in `env.py`, autogenerate will think there are no tables and generate nothing (or drop tables that exist in the DB).

## [348. FastAPI Performance Tips](../../python-notes/11-fastapi/348-fastapi-performance-tips.md)

**Q1. Why is my `async def` endpoint slow?**

**A.** Most often something inside is blocking (sync DB driver, `requests`, `time.sleep`, CPU loop). Use awaitable libraries, or use plain `def`, or `run_in_threadpool`.

**Q2. How many workers should I run?**

**A.** Start with about one per CPU core (gunicorn rule of thumb: 2 x cores + 1 for sync workers, fewer for async). In containers, set workers by the CPU limit and scale replicas horizontally.

**Q3. What is the N+1 problem?**

**A.** One query for the list plus one query per item for a related row. Fix with `joinedload`/`selectinload` or a JOIN.

**Q4. When do you use BackgroundTasks vs Celery?**

**A.** `BackgroundTasks` for small, quick follow-up work in the same process (send an email). Celery/RQ/ARQ for long, retryable or heavy jobs that must survive a restart.

**Q5. Does GZip always help?**

**A.** It helps for large text/JSON (over ~1 KB). It wastes CPU on tiny or already-compressed bodies (images). Often the reverse proxy (nginx) does compression instead.

**Q. Tricky interview question**

**Q**: 5 clients call each route simultaneously; each does 0.2 s of "waiting". Predict the total time.

```python
@app.get("/blocking")
async def a(): time.sleep(0.2); return 1

@app.get("/sync")
def b(): time.sleep(0.2); return 1

@app.get("/nb")
async def c(): await asyncio.sleep(0.2); return 1
```

**A.**

```
/blocking  ~1.0 s   (requests run one after another)
/sync      ~0.2 s   (thread pool, default 40 threads)
/nb        ~0.2 s   (cooperative switching)
```
The `async def` route with `time.sleep` is the slowest, even though it looks "more async". (Measured: 1.0, 0.2, 0.2.)

## [349. FastAPI Security Checklist](../../python-notes/11-fastapi/349-fastapi-security-checklist.md)

**Q1. 401 vs 403?**

**A.** 401 means "not authenticated" (no or bad credentials). 403 means "authenticated but not allowed".

**Q2. Why `secrets.compare_digest` / `hmac.compare_digest` instead of `==`?**

**A.** `==` can stop at the first different character, leaking timing information. The digest comparison takes the same time regardless.

**Q3. What does CORS protect?**

**A.** Browsers block cross-origin JavaScript from reading responses unless the server allows the origin. It does NOT protect your API from curl or other servers; you still need authentication.

**Q4. What is mass assignment and how does Pydantic help?**

**A.** Client sends extra fields (`is_admin`) and the server blindly saves them. Use separate input schemas, `extra="forbid"`, and never `Model(**request_json)` into a DB model with privileged fields.

**Q5. Where should rate limiting live?**

**A.** Ideally at the edge (nginx, API gateway, Cloudflare). In the app, use Redis-backed limiting (e.g. `slowapi`/custom) because in-memory counters are per worker.

**Q. Tricky interview question**

**Q**: You hash the same password twice with a random salt. Are the two stored values equal? Can both verify the password?

```python
print(hash_password("a") == hash_password("a"))
print(verify_password("a", hash_password("a")))
```

**A.**

```
False
True
```
Each hash includes its own random salt, so two users with the same password get different stored values (attackers cannot reuse a lookup table), yet `verify_password` re-hashes using the stored salt and matches. (Verified by running.)

## [350. FastAPI Deployment](../../python-notes/11-fastapi/350-fastapi-deployment.md)

**Q1. Uvicorn vs Gunicorn?**

**A.** Uvicorn is the ASGI server. Gunicorn is a process manager that can start many Uvicorn workers, restart crashed ones and handle signals. Modern Uvicorn can also run `--workers N` itself; in Kubernetes many teams run one Uvicorn process per container and scale with pods.

**Q2. How many workers?**

**A.** Start near the number of CPU cores available to the container, then load-test. In Kubernetes prefer 1-2 workers per pod and more replicas.

**Q3. Why a reverse proxy?**

**A.** TLS termination, buffering slow clients, static files, rate limits, compression and routing several services under one domain.

**Q4. How do you deploy without downtime?**

**A.** Rolling update: start new instances, wait until `/ready` passes, shift traffic, drain old instances (graceful shutdown). Keep migrations backward compatible.

**Q5. Where do secrets go?**

**A.** Environment variables injected at runtime from a secrets manager. Not in git, not in the Dockerfile, not in the image.

**Q. Tricky interview question**

**Q**: Two workers run this app. You call `/hit` six times. What might you see?

```python
hits = 0

@app.get("/hit")
def hit():
    global hits
    hits += 1
    return {"hits": hits}
```

**A.**

```
{"hits":1}
{"hits":2}
{"hits":1}
{"hits":2}
{"hits":3}
{"hits":4}
```
This is a real output from `uvicorn --workers 2`: each worker process keeps its own `hits`, so the numbers jump around depending on which worker answers (the exact sequence varies). Shared counters, caches and sessions must live in Redis or a database. (Verified by running.)

## [Django REST Framework and Flask](../../python-notes/11-fastapi/django-rest-framework-and-flask.md)

**Q. What is DRF's ModelSerializer?**

**A.** It defines serialization and validation using a Django model, with explicit allowed fields and customization for cross-field validation. Keep owner assignment in trusted server code.

**Q. Authentication versus permission?**

**A.** Authentication establishes identity. Permissions determine whether that identity can perform an operation. Filter object queries by the caller, and test both list and detail behavior.

**Q. Django migrations versus Alembic?**

**A.** Django generates model migration operations through its migration system. Alembic manages SQLAlchemy schema changes. Review generated migration scripts, plan data backfills and test compatibility before rollout.

**Q. How do you diagnose an N+1 query in Django?**

**A.** Count SQL queries for a representative list endpoint, then apply `select_related` to appropriate single-valued relationships or `prefetch_related` to collections. Compare query count, result correctness and memory cost.

**Q. When should you choose Flask, Django or FastAPI?**

**A.** Consider the existing codebase, expected request workload, admin/ORM needs, async integrations, and team expertise. Verify performance using representative traffic and database queries.

**Q. How can you test the same mobile API against all three frameworks?**

**A.** Define the HTTP contract (status, payload, auth and pagination), then exercise equivalent fixtures with each framework's client and a shared set of contract assertions.
