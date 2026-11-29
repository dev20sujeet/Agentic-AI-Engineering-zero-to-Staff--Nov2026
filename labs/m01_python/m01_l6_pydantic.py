# uv add pydantic 
# uv add did three things: it installed the package into .venv, added it to pyproject.toml, and pinned the exact versions in uv.lock.
# RUN: uv run labs/m01_python/m01_l6_pydantic.py
"""
=====================================================================
 M01 - L6 : Pydantic models
=====================================================================

WHAT THIS LAB TEACHES
---------------------
How to check that data has the right SHAPE before your code uses it,
and see a clear error when it doesn't. Pydantic is the "bouncer at the
door" for every tool input and every model output in agent code.

CONCEPTS IN PLAIN WORDS
-----------------------
1. MODEL (a Pydantic class)
   A description of what valid data looks like: which fields, which types,
   which limits. You write it once; Pydantic checks every record against it.
   Everyday example: an airline check-in desk. Name must match, bag must be
   under 23 kg, passport required. Anything else is turned away AT THE DOOR,
   not discovered mid-flight.

2. FIELD
   One named piece of the model, with a type and optional rules:
     city: str = Field(min_length=1)        -> text, at least 1 character
     days: int = Field(default=1, ge=1, le=7) -> whole number from 1 to 7

3. VALIDATION
   Creating a model object RUNS the checks. Good data -> an object.
   Bad data -> ValidationError that lists EVERY problem at once.

4. COERCION (lax mode)
   Pydantic fixes harmless differences: "3" (text) becomes 3 (int).
   It refuses real nonsense: "three" is not an int.

5. extra="forbid"
   Reject fields the model doesn't know, e.g. "town" when it expects "city".
   This catches the wrong-argument-name bug from Lesson 3 BEFORE the call.

6. Literal
   Allow only specific values: role must be "user", "assistant" or "tool_result".

7. JSON IN / OUT
   model_validate_json(text) -> parse AND validate JSON text in one step
   model_dump()              -> back to a plain dict
   model_json_schema()       -> the JSON Schema you send to an LLM as a tool definition

WHY THIS MATTERS FOR AGENTS
---------------------------
Model output is UNTRUSTED input. Validate tool arguments with a Pydantic
model before calling the tool, and send any ValidationError back to the
model so it can fix its request. The same model also GENERATES the schema
that tells the LLM what arguments the tool takes.

SETUP (once)
------------
  uv add pydantic

HOW TO RUN
----------
  uv run labs/m01_python/m01_l6_pydantic.py
"""

import json                                                    # to pretty-print dicts and schemas
from typing import Literal                                     # Literal = "only these exact values are allowed"

from pydantic import BaseModel, ConfigDict, Field, ValidationError   # the four Pydantic pieces we use
import pydantic                                                # imported to print the installed version

print(f"(pydantic {pydantic.VERSION})\n")                      # shows which version uv installed

# =====================================================================
# 1. THE PROBLEM: a plain dict accepts nonsense silently
# =====================================================================
raw_input = {"city": 123, "days": "three"}                     # what a confused model might send

print("1) THE PROBLEM: plain dicts don't check anything")      # section title
print(f"   accepted without complaint: {raw_input}")           # no error here...
print("   ...the bug only shows up later, deep inside your tool")   # ...it explodes somewhere else, later

# =====================================================================
# 2. DEFINE A MODEL and create a valid object
# =====================================================================
class WeatherInput(BaseModel):                                 # inherit from BaseModel = "this is a Pydantic model"
    """Arguments for the get_weather tool."""                  # docstring: becomes the schema description (section 8)
    model_config = ConfigDict(extra="forbid")                  # reject any field we didn't define (section 5)
    city: str = Field(min_length=1, description="City name, e.g. Chicago")       # required text, at least 1 char
    days: int = Field(default=1, ge=1, le=7, description="Forecast days, 1 to 7")  # optional; ge = >=, le = <=

good = WeatherInput(city="Chicago")                            # creating the object RUNS validation

print("\n2) DEFINE A MODEL")                                   # section title
print(f"   object       : {good!r}")                           # !r shows the model's full representation
print(f"   good.city    : {good.city}")                        # fields are attributes: use a dot, not ["city"]
print(f"   good.days    : {good.days}   <- default used")      # we didn't pass days, so default 1 was filled in

# =====================================================================
# 3. COERCION: harmless differences are fixed
# =====================================================================
coerced = WeatherInput(city="Seattle", days="3")               # days given as TEXT "3"

print("\n3) COERCION")                                         # section title
print(f"   input days   : '3'  (str)")                         # what we passed in
print(f"   stored days  : {coerced.days!r}  ({type(coerced.days).__name__})")   # Pydantic converted it to int 3

# =====================================================================
# 4. BAD DATA: ValidationError lists EVERY problem at once
# =====================================================================
def show_errors(label: str, data: dict) -> None:               # helper: try to validate, print the problems
    print(f"   {label}: {data}")                               # show the input being tested
    try:                                                       # Lesson 5: risky code goes in try
        WeatherInput(**data)                                   # ** unpacks the dict into fields (Lesson 3)
        print("      OK")                                      # only reached if the data was valid
    except ValidationError as e:                               # Pydantic's error type
        print(f"      {e.error_count()} error(s):")            # how many problems were found
        for err in e.errors():                                 # e.errors() = a list of dicts, one per problem
            field = ".".join(str(p) for p in err["loc"])       # loc = where the problem is, e.g. ('city',)
            print(f"      - {field}: {err['msg']}")            # msg = a human-readable explanation

print("\n4) BAD DATA")                                         # section title
show_errors("empty city   ", {"city": ""})                     # breaks min_length=1
show_errors("days too big ", {"city": "Chicago", "days": 30})  # breaks le=7
show_errors("two problems ", {"city": "", "days": "three"})    # BOTH problems reported together
show_errors("missing city ", {"days": 2})                      # city is required

# =====================================================================
# 5. extra="forbid": catch the wrong argument name BEFORE calling the tool
# =====================================================================
print("\n5) WRONG ARGUMENT NAME (the Lesson 3 bug)")            # section title
show_errors("town not city", {"town": "Chicago"})              # unknown field AND missing required field

# =====================================================================
# 6. JSON IN / JSON OUT
# =====================================================================
model_reply = '{"city": "Seattle", "days": 2}'                 # tool arguments as raw JSON text from a model
parsed = WeatherInput.model_validate_json(model_reply)         # parse AND validate in one step (replaces json.loads + checks)

print("\n6) JSON IN / JSON OUT")                               # section title
print(f"   from JSON text  : {parsed!r}")                      # a validated object
print(f"   model_dump()    : {parsed.model_dump()}")           # back to a plain Python dict
print(f"   model_dump_json : {parsed.model_dump_json()}")      # back to compact JSON text

# =====================================================================
# 7. NESTED MODELS + Literal: validate a whole conversation
# =====================================================================
class Message(BaseModel):                                      # one turn of the conversation (Lesson 2 shape)
    role: Literal["user", "assistant", "tool_result"]          # ONLY these three values are allowed
    content: str                                               # the text of the turn

class Conversation(BaseModel):                                 # a model that contains other models
    messages: list[Message]                                    # a list where EVERY item must be a valid Message

print("\n7) NESTED MODELS + Literal")                          # section title
ok_convo = Conversation(messages=[                             # plain dicts go in; Pydantic turns them into Message objects
    {"role": "user", "content": "Weather in Chicago?"},
    {"role": "assistant", "content": "39F, windy."},
])
print(f"   valid conversation: {len(ok_convo.messages)} messages, "
      f"first role = {ok_convo.messages[0].role}")             # nested objects use dots all the way down

try:                                                           # now a conversation with a bad turn
    Conversation(messages=[
        {"role": "user", "content": "Hi"},
        {"role": "system", "content": "be nice"},              # "system" is not in our Literal list
    ])
except ValidationError as e:                                   # catch it
    for err in e.errors():                                     # each problem
        field = ".".join(str(p) for p in err["loc"])           # loc includes the LIST POSITION: messages.1.role
        print(f"   - {field}: {err['msg']}")                   # tells you exactly which turn and which field

# =====================================================================
# 8. JSON SCHEMA: the tool definition you send to the LLM
# =====================================================================
schema = WeatherInput.model_json_schema()                      # Pydantic writes the JSON Schema for you

print("\n8) JSON SCHEMA (this is what the model sees as the tool's parameters)")   # section title
print(json.dumps(schema, indent=2))                            # pretty-print it (Lesson 4)

# =====================================================================
# INTERVIEW SECTION: possible questions and model answers
# =====================================================================
# [NOVICE] Q1. What is Pydantic and why do agent developers use it?
#   A. A library that validates data against a typed model (a class with typed fields and rules).
#      Agents receive untrusted data from LLMs and APIs; Pydantic rejects bad data at the boundary
#      with a clear error, instead of letting it crash something deep inside a tool.
#
# [BEGINNER] Q2. Type hints alone vs a Pydantic model?
#   A. Python ignores type hints at runtime (Lesson 3, Q6): city: str accepts 123 without a word.
#      A Pydantic model ENFORCES the types and rules (min_length, ge/le, Literal) when the object
#      is created, and raises ValidationError if they're broken.
#
# [BEGINNER] Q3. What is coercion, and when is it a problem?
#   A. In the default "lax" mode Pydantic converts harmless differences, like "3" -> 3.
#      It's a problem when you need exact types (money, IDs): use strict mode
#      (ConfigDict(strict=True) or Field(strict=True)) and then "3" is rejected.
#
# [INTERMEDIATE] Q4. Why does ValidationError report ALL problems at once?
#   A. So the caller can fix everything in one round. For agents this matters: you send the full
#      error list back to the model and it corrects every field in ONE retry, instead of one at a
#      time, which saves calls, tokens and latency.
#
# [INTERMEDIATE] Q5. Why set extra="forbid" on tool input models?
#   A. Models sometimes invent parameter names ("town" instead of "city"). With the default
#      (extra="ignore"), the bad field is silently DROPPED and you get a confusing "city missing"
#      error, or worse, a default value is used. Forbid makes the real mistake visible.
#
# [INTERMEDIATE] Q6. Pydantic v1 vs v2: what changed?
#   A. v2 (2023) rewrote the core in Rust (pydantic-core) and is much faster.
#      [OLD] v1 methods .dict(), .json(), .parse_raw(), .schema() and class Config:
#      replaced by .model_dump(), .model_dump_json(), .model_validate_json(), .model_json_schema()
#      and model_config = ConfigDict(...). Old tutorials still show v1 code.
#
# [ADVANCED] Q7. How does a Pydantic model connect to LLM tool calling and structured outputs?
#   A. model_json_schema() produces the JSON Schema of the parameters, which is what a tool
#      declaration (or a structured-output schema) contains. The google-genai SDK can accept a
#      Pydantic model as a response schema directly. The flow is: model -> schema sent to the LLM ->
#      the LLM returns JSON -> model_validate_json() -> a typed object your code trusts.
#
# [ADVANCED] Q8. Structured output guarantees valid JSON. Do you still need validation?
#   A. Yes. Constrained decoding guarantees the SHAPE matches the schema, not that the VALUES are
#      correct or allowed by business rules (a real city, a date in the future, an amount within
#      a limit). Some schema features may also be unsupported by a provider. Validate values in code.
#
# [STAFF] Q9. Five teams add tools to one agent platform. How do you keep tool inputs safe and consistent?
#   A. Every tool declares a Pydantic input model (and output model); the platform generates the
#      LLM schema from it, validates every call centrally, rejects extra fields, and returns
#      validation errors to the model in one format. Version the models like APIs so changes don't
#      break callers, and add evals that measure how often each tool's calls fail validation.
#
# CRUX TO REMEMBER: one model = the schema the LLM sees + the bouncer that checks what comes back.
#                   Shape is guaranteed by validation; correctness still needs business checks.