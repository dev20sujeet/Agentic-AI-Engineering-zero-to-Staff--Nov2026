# RUN: uv run labs/m01_python/m01_l5_errors.py
"""
=====================================================================
 M01 - L5 : Errors
=====================================================================

WHAT THIS LAB TEACHES
---------------------
How to stop one failing tool from crashing the whole agent:
catch the error, turn it into a message, and keep going.

CONCEPTS IN PLAIN WORDS
-----------------------
1. EXCEPTION (error)
   Python's way of saying "I can't do this". If nobody catches it, the
   program STOPS and prints a traceback (the red error text).
   Everyday example: a fire alarm. If nobody responds, the whole building
   empties out.

2. TRY / EXCEPT
   try:    "attempt this risky code"
   except: "if THIS kind of error happens, do this instead of crashing"

3. ERROR TYPES (the most common ones in agent code)
   KeyError          -> dict key missing          d["missing"]
   TypeError         -> wrong kind of value/args  "a" + 1,  add(a=1) without b
   ValueError        -> right type, bad value     int("abc")
   IndexError        -> list position missing     [][0]
   ZeroDivisionError -> dividing by zero          1 / 0
   ConnectionError   -> network problem           API down

4. ELSE and FINALLY
   else:    runs only if NO error happened
   finally: runs ALWAYS, error or not (cleanup, logging, closing files)

5. RAISE
   YOU create an error on purpose when input is bad:
   raise ValueError("city must not be empty")

6. CUSTOM EXCEPTION
   Your own error type, e.g. ToolError, so you can tell "a tool failed on
   purpose" apart from "Python itself broke".

7. RETRY
   Some errors are temporary (network blips). Try again a few times, waiting a
   little longer each time, then give up.

WHY THIS MATTERS FOR AGENTS
---------------------------
Models send wrong arguments, call tools that don't exist, and APIs go down.
A production agent catches each failure, sends the error BACK to the model
as the tool result (so it can fix its request), and keeps the loop alive.

HOW TO RUN
----------
  uv run labs/m01_python/m01_l5_errors.py
"""

import time                                           # time.sleep() lets us wait between retries

# =====================================================================
# 1. TRY / EXCEPT: catch an error instead of crashing
# =====================================================================
def divide(a, b):                                     # a simple tool that CAN fail
    return a / b                                      # if b is 0, Python raises ZeroDivisionError

print("1) TRY / EXCEPT")                              # section title
try:                                                  # start of the "risky" block
    print(f"   10 / 2 = {divide(10, 2)}")             # works: prints 5.0
    print(f"   10 / 0 = {divide(10, 0)}")             # fails HERE: jumps straight to except
    print("   this line never runs")                  # skipped, because the line above raised an error
except ZeroDivisionError as e:                        # catch only this type; e holds the error object
    print(f"   caught ZeroDivisionError: {e}")        # str(e) is Python's message: "division by zero"
print("   ...and the program keeps going")            # proof we didn't crash

# =====================================================================
# 2. DIFFERENT ERROR TYPES you will meet in agent code
# =====================================================================
risky_actions = [                                     # a list of tiny functions; lambda = a one-line function with no name
    lambda: {"role": "user"}["content"],              # KeyError: the dict has no "content" key
    lambda: "tokens: " + 42,                          # TypeError: can't add text and a number
    lambda: int("abc"),                               # ValueError: "abc" is text, but not a number
    lambda: [][0],                                    # IndexError: an empty list has no position 0
]

print("\n2) DIFFERENT ERROR TYPES")                   # section title
for action in risky_actions:                          # run each risky action in turn
    try:                                              # attempt it
        action()                                      # call the tiny function: each one raises an error
    except (KeyError, TypeError, ValueError, IndexError) as e:   # a tuple catches any of these four types
        print(f"   {type(e).__name__:<11}: {e}")      # show the error TYPE name and its message

# =====================================================================
# 3. TRY / EXCEPT / ELSE / FINALLY: the full shape
# =====================================================================
def parse_tokens(text):                               # turn text like "120" into the number 120
    print(f"   parsing {text!r}")                     # show which input we're working on
    try:                                              # risky part
        value = int(text)                             # may raise ValueError
    except ValueError:                                # bad input
        print("      except  -> not a number, using 0")
        value = 0                                     # fall back to a safe default
    else:                                             # runs ONLY if try had no error
        print("      else    -> parsed fine")
    finally:                                          # runs ALWAYS, error or not
        print("      finally -> always runs (cleanup, logging, timers)")
    return value                                      # hand back the number (or the fallback 0)

print("\n3) TRY / EXCEPT / ELSE / FINALLY")           # section title
print(f"   result = {parse_tokens('120')}")           # good input path: try -> else -> finally
print(f"   result = {parse_tokens('abc')}")           # bad input path: try -> except -> finally

# =====================================================================
# 4. RAISE YOUR OWN ERRORS (with a custom type)
# =====================================================================
class ToolError(Exception):                           # our own error type; inherits everything from Exception
    """An error a tool raises on purpose, with a message the model can read."""

def get_weather(city: str) -> str:                    # a tool that checks its own input
    if not city:                                      # empty string "" is falsy (Lesson 1)
        raise ValueError("city must not be empty")    # stop now and explain what's wrong
    fake = {"Chicago": "39F, windy"}                  # fake data
    if city not in fake:                              # a city we don't know
        raise ToolError(f"no weather data for {city!r}")   # raise OUR error type with a clear message
    return fake[city]                                 # normal path: return the weather

print("\n4) RAISE YOUR OWN ERRORS")                   # section title
for city in ["Chicago", "", "Paris"]:                 # one good input and two bad ones
    try:                                              # attempt the tool
        print(f"   {city!r:<10} -> {get_weather(city)}")    # only prints if get_weather succeeded
    except (ValueError, ToolError) as e:              # catch either of our expected failures
        print(f"   {city!r:<10} -> {type(e).__name__}: {e}")   # show which error and why

# =====================================================================
# 5. SAFE run_tool: errors become RESULTS, the loop never crashes
# =====================================================================
def add(a: int, b: int) -> int:                       # simple math tool
    return a + b                                      # returns the sum

TOOLS = {"get_weather": get_weather, "add": add, "divide": divide}   # the registry from Lesson 3

def run_tool(tool_call: dict) -> dict:                # ALWAYS returns a dict, never crashes
    name = tool_call.get("tool", "")                  # .get = safe even if the key is missing (Lesson 2)
    args = tool_call.get("input", {})                 # default to no arguments
    if name not in TOOLS:                             # unknown tool: report it, don't crash
        return {"ok": False, "error": f"unknown tool {name!r}"}
    try:                                              # the risky part: running code with model-chosen inputs
        result = TOOLS[name](**args)                  # the Lesson 3 key line
        return {"ok": True, "result": result}         # success: wrap the result
    except Exception as e:                            # at this BOUNDARY, catch any normal error...
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}   # ...and turn it into a message for the model

calls = [                                             # five requests a model might send
    {"tool": "get_weather", "input": {"city": "Chicago"}},   # fine
    {"tool": "add",         "input": {"a": 18}},              # missing argument b -> TypeError
    {"tool": "divide",      "input": {"a": 1, "b": 0}},       # divide by zero
    {"tool": "get_weather", "input": {"city": "Paris"}},      # our ToolError
    {"tool": "send_email",  "input": {}},                     # tool doesn't exist
]

print("\n5) SAFE run_tool: errors become results, the loop never crashes")   # section title
ok_count = 0                                          # count the successes
for call in calls:                                    # handle every request in order
    outcome = run_tool(call)                          # never raises, always returns a dict
    if outcome["ok"]:                                 # success path
        ok_count += 1                                 # += 1 means "add one to the counter"
        print(f"   OK    {call['tool']:<12} -> {outcome['result']}")
    else:                                             # failure path: this message would go back to the model
        print(f"   ERROR {call['tool']:<12} -> {outcome['error']}")
print(f"   finished all {len(calls)} calls: {ok_count} ok, {len(calls) - ok_count} errors")   # the loop survived all 5

# =====================================================================
# 6. RETRY A FLAKY TOOL (temporary failures)
# =====================================================================
attempts_seen = {"count": 0}                          # remembers how many times the tool was called

def flaky_search(query: str) -> str:                  # pretend network tool: fails twice, then works
    attempts_seen["count"] += 1                       # count this attempt
    if attempts_seen["count"] < 3:                    # attempts 1 and 2...
        raise ConnectionError("service temporarily unavailable")   # ...fail like a real network blip
    return f"results for {query!r}"                   # attempt 3 succeeds

def call_with_retry(func, max_attempts=3, **kwargs):  # **kwargs passes the tool's own arguments through (Lesson 3)
    for attempt in range(1, max_attempts + 1):        # attempt 1, 2, 3
        try:                                          # try the tool
            result = func(**kwargs)                   # call it with its arguments
            print(f"   attempt {attempt}: success")
            return result                             # success: leave the function now
        except ConnectionError as e:                  # retry ONLY temporary network errors
            print(f"   attempt {attempt}: failed ({e})")
            time.sleep(0.1 * 2 ** attempt)            # exponential backoff: wait 0.2s, then 0.4s ...
    raise ToolError(f"gave up after {max_attempts} attempts")   # every attempt failed: report it clearly

print("\n6) RETRY A FLAKY TOOL")                      # section title
print(f"   final: {call_with_retry(flaky_search, query='agents')}")   # the retry lines print first, then the final result

# =====================================================================
# INTERVIEW SECTION: possible questions and model answers
# =====================================================================
# [NOVICE] Q1. What is an exception, and what does try/except do?
#   A. An exception is Python signalling that an operation failed. If it isn't caught, the
#      program stops with a traceback. try runs the risky code; except catches a named error
#      type and runs a fallback instead, so the program continues.
#
# [BEGINNER] Q2. Why catch specific exceptions instead of a bare `except:`?
#   A. A bare except catches EVERYTHING, including Ctrl+C (KeyboardInterrupt) and SystemExit,
#      and hides real bugs behind a silent fallback. Catch the types you expect (ValueError,
#      KeyError...) and let truly unexpected errors surface.
#
# [BEGINNER] Q3. What's the difference between else and finally?
#   A. else runs only when the try block raised NO error. finally runs ALWAYS, error or not,
#      so it's where cleanup goes: closing files, stopping timers, writing a log line.
#
# [INTERMEDIATE] Q4. When should a tool RAISE an error instead of returning one?
#   A. Inside your own code, raise: it stops bad data early and is easy to test.
#      At the boundary where results go back to the model (run_tool), convert errors into a
#      result message. Custom types like ToolError separate "expected tool failure" from bugs.
#
# [INTERMEDIATE] Q5. run_tool catches the broad `Exception`. Doesn't that contradict Q2?
#   A. It's deliberate at ONE boundary. The agent loop must survive any tool failure, so
#      run_tool turns every normal error into a message. It still doesn't catch KeyboardInterrupt
#      (that isn't a subclass of Exception). In production it also logs the full traceback,
#      so bugs aren't hidden. Everywhere else, catch specific types.
#
# [ADVANCED] Q6. Which errors should an agent retry, and how?
#   A. Retry TRANSIENT failures: timeouts, connection errors, HTTP 429 (rate limit), 500/503.
#      Don't retry PERMANENT ones: 400 bad request, 401/403 auth, validation errors.
#      Use exponential backoff with jitter (random extra delay) and a max attempt count.
#      Retrying side-effect tools (send email, charge a card) needs idempotency keys,
#      or the action happens twice.
#
# [ADVANCED] Q7. What should the error message sent back to the model look like?
#   A. Short, specific and actionable: "city must be one of: Chicago, Seattle" beats a stack trace.
#      Never include secrets, API keys, internal paths or full tracebacks. Those go to your logs,
#      not to the model.
#
# [STAFF] Q8. Design failure handling for an agent calling 20 external tools in production.
#   A. A timeout on every call; retries with backoff and jitter for transient errors only;
#      circuit breakers that stop calling a tool that keeps failing; step, token and cost budgets
#      on the loop; errors classified as model error, tool error or infrastructure error;
#      structured logs and traces with run_id; and alerts on error-rate spikes.
#      Without these, one dependency outage turns into a retry storm that makes it worse.
#
# CRUX TO REMEMBER: catch specific errors inside, convert all errors to messages at the tool
#                   boundary, retry only what's temporary, and never let one tool kill the loop.