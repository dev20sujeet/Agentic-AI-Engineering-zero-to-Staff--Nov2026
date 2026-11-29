# RUN: uv run labs/m01_python/m01_l7_async_http.py
"""
=====================================================================
 M01 - L7 : HTTP and async
=====================================================================

WHAT THIS LAB TEACHES
---------------------
1) Call a REAL web API from Python with httpx (live weather, no API key).
2) Turn it into a real agent tool: get_weather(city).
3) Handle the two failures every web call has: bad requests and timeouts.
4) Run 3 calls ONE AFTER ANOTHER, then ALL AT ONCE with async/await,
   and measure the difference.

CONCEPTS IN PLAIN WORDS
-----------------------
1. HTTP REQUEST / RESPONSE
   Your code sends a REQUEST (a URL + parameters) to a server; the server sends
   back a RESPONSE: a STATUS CODE (200 = OK, 400 = your mistake, 500 = their
   mistake) and a BODY (usually JSON, Lesson 4).
   Everyday example: ordering at a counter. You hand over an order slip
   (request); you get food or "sorry, we're out" (response + status).

2. httpx
   A modern Python library for HTTP calls. It does normal (sync) calls AND
   async calls with almost the same code. LLM SDKs use it under the hood.

3. QUERY PARAMETERS
   Extra inputs added to the URL after "?": ...forecast?latitude=41.88&longitude=-87.63
   With httpx you pass them as a dict: params={"latitude": 41.88, ...}

4. TIMEOUT
   The longest you're willing to wait. Without one, a hung server can freeze
   your agent forever.

5. SYNC (one after another)
   Call 1 -> wait -> call 2 -> wait -> call 3 -> wait.  Total = sum of all waits.

6. ASYNC (all at once)
   Start call 1, 2 and 3, then wait for all of them together. While one call is
   waiting on the network, Python works on the others. Total ~ the slowest call.
   Everyday example: one waiter taking orders at 3 tables while the kitchen
   cooks, instead of standing at table 1 until its food arrives.
     async def   -> defines a function that CAN pause while waiting
     await       -> "pause here until this finishes; do other work meanwhile"
     asyncio.gather(...) -> start several awaitable calls and wait for ALL of them
     asyncio.run(main()) -> the starting switch that runs async code

WHY THIS MATTERS FOR AGENTS
---------------------------
Every LLM call and most tools are network calls: slow, sometimes failing.
Timeouts and error handling keep the agent alive; async lets an agent run
independent tool calls (or several LLM calls) in parallel and finish faster.

THE API WE USE
--------------
Open-Meteo forecast API (free, no key for non-commercial use):
  https://open-meteo.com/en/docs

SETUP (once)
------------
  uv add httpx

HOW TO RUN
----------
  uv run labs/m01_python/m01_l7_async_http.py
  (needs internet; your temperatures and timings will differ from the example)
"""

import asyncio                                   # Python's built-in engine for async code
import time                                      # time.perf_counter() = a precise stopwatch

import httpx                                     # the HTTP library (installed with: uv add httpx)

URL = "https://api.open-meteo.com/v1/forecast"   # the weather API endpoint (no key needed)

CITIES = {                                       # city name -> (latitude, longitude)
    "Chicago":  (41.88, -87.63),
    "Seattle":  (47.61, -122.33),
    "New York": (40.71, -74.01),
}

def build_params(lat: float, lon: float) -> dict:          # builds the query parameters for one city
    return {
        "latitude": lat,                                   # where on Earth
        "longitude": lon,
        "current": "temperature_2m,wind_speed_10m",        # which current readings we want
        "temperature_unit": "fahrenheit",                  # F instead of the default C
        "wind_speed_unit": "mph",                          # mph instead of the default km/h
    }

def describe(data: dict) -> str:                           # turns the API's JSON into one short line for the model
    now = data["current"]                                  # the "current" block holds the readings
    return f"{now['temperature_2m']}F, wind {now['wind_speed_10m']} mph"

# =====================================================================
# 1. ONE REAL HTTP CALL (sync)
# =====================================================================
print("1) ONE REAL HTTP CALL")                                            # section title
with httpx.Client(timeout=10.0) as client:                                # a Client reuses connections; 'with' closes it at the end
    response = client.get(URL, params=build_params(*CITIES["Chicago"]))  # * unpacks the (lat, lon) tuple into 2 arguments
    print(f"   status code : {response.status_code}")                    # 200 means OK
    print(f"   full URL    : {response.request.url}")                    # httpx built the ?a=1&b=2 part from our dict
    response.raise_for_status()                                           # raises an error if the status is 4xx or 5xx
    data = response.json()                                                # body JSON -> Python dict (Lesson 4)
    print(f"   top keys    : {list(data.keys())}")                        # what the API sent back
    print(f"   current     : {data['current']}")                          # the readings, as a dict
    print(f"   for a model : {describe(data)}")                           # the short text a tool would return

# =====================================================================
# 2. A REAL TOOL: get_weather(city)
# =====================================================================
def get_weather(client: httpx.Client, city: str) -> str:   # the fake tool from M00 is now REAL
    if city not in CITIES:                                 # we only know a few cities
        return f"ERROR: unknown city {city!r}"             # error as a message, not a crash (Lesson 5)
    lat, lon = CITIES[city]                                # unpack the tuple into two variables
    r = client.get(URL, params=build_params(lat, lon))     # the network call
    r.raise_for_status()                                   # stop if the API said no
    return describe(r.json())                              # one short line for the model

print("\n2) A REAL TOOL")                                  # section title
with httpx.Client(timeout=10.0) as client:                 # one client for all calls in this block
    for city in ["Chicago", "Paris"]:                      # one known city, one unknown
        print(f"   get_weather({city!r}) -> {get_weather(client, city)}")   # call the tool and show what it returns

# =====================================================================
# 3. THE TWO FAILURES EVERY WEB CALL HAS
# =====================================================================
print("\n3) FAILURES: bad request and timeout")             # section title

with httpx.Client(timeout=10.0) as client:                 # (a) bad request: latitude 999 doesn't exist
    try:
        r = client.get(URL, params=build_params(999, 0))   # the server will answer 400
        r.raise_for_status()                               # turns 400 into an exception
    except httpx.HTTPStatusError as e:                     # the error type for 4xx / 5xx answers
        reason = e.response.json().get("reason", "?")      # Open-Meteo explains the problem in a "reason" field
        print(f"   HTTP {e.response.status_code} : {reason}")

try:                                                       # (b) timeout: allow only 0.001 seconds
    with httpx.Client(timeout=0.001) as client:            # far too short for any real network call
        client.get(URL, params=build_params(*CITIES["Chicago"]))
except httpx.TimeoutException as e:                        # covers connect / read / write / pool timeouts
    print(f"   timeout  : {type(e).__name__} -> the agent would retry or report it (Lesson 5)")

# =====================================================================
# 4. THREE CALLS ONE AFTER ANOTHER (sync)
# =====================================================================
print("\n4) SYNC: one after another")                       # section title
start = time.perf_counter()                                # start the stopwatch
with httpx.Client(timeout=10.0) as client:                 # one shared client
    for city in CITIES:                                    # loop over the dict's keys: the 3 city names
        t0 = time.perf_counter()                           # time each call on its own
        result = get_weather(client, city)                 # wait for THIS call before starting the next
        print(f"   {city:<9} {result:<28} ({time.perf_counter() - t0:.2f}s)")
sync_total = time.perf_counter() - start                   # total time for all three
print(f"   TOTAL sync : {sync_total:.2f}s  (about the SUM of the three)")

# =====================================================================
# 5. THREE CALLS AT THE SAME TIME (async)
# =====================================================================
async def get_weather_async(client: httpx.AsyncClient, city: str) -> str:   # 'async def' = this function can pause
    lat, lon = CITIES[city]                                         # same logic as get_weather
    t0 = time.perf_counter()                                        # time this call
    r = await client.get(URL, params=build_params(lat, lon))        # 'await' = pause HERE; other calls run meanwhile
    r.raise_for_status()                                            # same error check
    return f"{city:<9} {describe(r.json()):<28} ({time.perf_counter() - t0:.2f}s)"

async def main() -> float:                                          # async code must live inside an async function
    start = time.perf_counter()                                     # start the stopwatch
    async with httpx.AsyncClient(timeout=10.0) as client:           # the async version of Client
        tasks = [get_weather_async(client, city) for city in CITIES]   # 3 calls PREPARED, none started yet
        results = await asyncio.gather(*tasks)                      # start ALL 3, wait until ALL are done; order is kept
    for line in results:                                            # results come back in the same order as tasks
        print(f"   {line}")
    return time.perf_counter() - start                              # total time for the whole batch

print("\n5) ASYNC: all at the same time")                           # section title
async_total = asyncio.run(main())                                   # asyncio.run = the on-switch for async code
print(f"   TOTAL async: {async_total:.2f}s  (about the SLOWEST one)")

# =====================================================================
# 6. COMPARE
# =====================================================================
print("\n6) COMPARE")                                               # section title
print(f"   sync  {sync_total:.2f}s  vs  async {async_total:.2f}s")
print(f"   async was {sync_total / async_total:.1f}x faster for 3 independent calls")

# =====================================================================
# INTERVIEW SECTION: possible questions and model answers
# =====================================================================
# [NOVICE] Q1. What happens in an HTTP call?
#   A. The client sends a request (method like GET or POST, a URL, parameters, headers, maybe a
#      body); the server returns a status code and a body. 2xx = success, 4xx = the caller's
#      mistake (bad input, auth), 5xx = the server's problem. LLM APIs are HTTP POST calls with JSON.
#
# [BEGINNER] Q2. Why always set a timeout?
#   A. Without one, a call to a hung server can wait forever, freezing the agent and holding
#      resources. httpx sets a default timeout (5 seconds), but you should choose one on purpose:
#      short for quick tools, longer for LLM calls that generate long answers (or use streaming).
#
# [BEGINNER] Q3. What does raise_for_status() do, and why not just read the JSON?
#   A. It raises HTTPStatusError for 4xx/5xx. Without it, an error page or an error JSON gets
#      parsed as if it were real data, and the bug appears later in a confusing place.
#
# [INTERMEDIATE] Q4. requests vs httpx?
#   A. [OLD] requests was the default HTTP library for years and is sync-only.
#      httpx has a very similar API plus async support (AsyncClient) and HTTP/2, which is why
#      modern SDKs, including the Anthropic and OpenAI Python SDKs, are built on httpx.
#
# [INTERMEDIATE] Q5. What do async and await actually do? Is it multithreading?
#   A. No. It's ONE thread running an event loop. 'await' marks a point where the function pauses
#      while waiting for I/O (network, disk) and lets the loop run other tasks. That helps
#      I/O-bound work like API calls. It does NOT speed up CPU-heavy work (use processes for that).
#
# [INTERMEDIATE] Q6. Why did async take about as long as the slowest call?
#   A. All three requests were in flight at the same time, so their waiting overlapped.
#      Sync total = sum of the calls; async total = roughly the max of the calls plus a little overhead.
#
# [ADVANCED] Q7. When can an agent run tool calls in parallel, and when must it not?
#   A. In parallel when the calls are INDEPENDENT (weather in 3 cities, search 3 sources); models
#      can request several tool calls in one turn for exactly this. Sequentially when one call
#      needs another's result, or when calls have side effects that must happen in order.
#      Also cap concurrency (an asyncio.Semaphore) so you don't hit rate limits (HTTP 429).
#
# [ADVANCED] Q8. Why reuse one Client instead of calling httpx.get() each time?
#   A. A Client keeps a connection pool: TCP and TLS connections are reused instead of being set
#      up again for every call, which cuts latency a lot. One client per app (or per task),
#      closed properly with 'with'/'async with'.
#
# [STAFF] Q9. An agent makes 5 LLM calls and 20 tool calls per request. How do you keep p95 latency low?
#   A. Parallelize independent work (asyncio.gather with a concurrency limit); stream LLM output;
#      reuse connection pools; set timeouts per call type; cache repeated tool results and stable
#      prompt prefixes; route easy steps to faster models; and trace every call (OpenTelemetry) so
#      you can see which span dominates p95 before optimizing.
#
# CRUX TO REMEMBER: every network call needs a timeout and error handling; independent calls
#                   should run concurrently (async + gather), dependent calls in order.