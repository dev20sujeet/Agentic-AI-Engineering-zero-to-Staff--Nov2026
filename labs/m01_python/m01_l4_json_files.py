# RUN: uv run labs/m01_python/m01_l4_json_files.py
"""
=====================================================================
 M01 - L4 : JSON and files
=====================================================================

WHAT THIS LAB TEACHES
---------------------
Turn Python data into JSON text and back, and save / load a whole
conversation to a file on disk using pathlib.

CONCEPTS IN PLAIN WORDS
-----------------------
1. JSON (JavaScript Object Notation)
   A TEXT format for data that every language and every API understands.
   It looks almost like Python dicts and lists, with small differences:
     Python   True / False / None   ->   JSON   true / false / null
     Python   'single' or "double"  ->   JSON   "double quotes ONLY"
   Everyday example: a shipping container. Any ship, truck or crane in the
   world can handle it, whatever is inside.

2. json.dumps  ("dump to string")
   Python dict/list  ->  JSON text.  Used when SENDING data out.

3. json.loads  ("load from string")
   JSON text  ->  Python dict/list.  Used when RECEIVING data, e.g. a model's
   tool request that arrives as text.

4. pathlib.Path
   A smart object for file and folder paths. Join paths with /, and check,
   create, read and write files with simple methods:
     folder / "file.json"     .exists()     .mkdir()     .read_text()     .write_text()

5. Path(__file__).parent
   "The folder this script lives in". Building paths from it means the script
   finds its files no matter which folder you run it from.

6. JSONDecodeError
   The error you get when text is NOT valid JSON. Models sometimes produce
   broken JSON, so agents must catch this.

WHY THIS MATTERS FOR AGENTS
---------------------------
Every API call sends JSON and receives JSON. Tool inputs arrive as JSON.
Saving the messages list to a .json file is the simplest form of agent
memory that survives a restart.

HOW TO RUN
----------
  uv run labs/m01_python/m01_l4_json_files.py
"""

import json                    # Python's built-in JSON library: dumps, loads, and errors
from pathlib import Path       # Path: the modern way to work with files and folders

# =====================================================================
# 1. PYTHON -> JSON TEXT  (json.dumps)
# =====================================================================
message = {"role": "assistant", "content": "Done.",        # a normal Python dict...
           "is_final": True, "error": None, "tokens": 42}  # ...with a bool, a None and an int inside
text = json.dumps(message)                                   # convert the dict into ONE string of JSON text

print("1) PYTHON -> JSON TEXT (json.dumps)")                 # section title
print(f"   python dict : {message}")                         # Python style: single quotes, True, None
print(f"   json text   : {text}")                            # JSON style: double quotes, true, null
print(f"   type now    : {type(text).__name__}")             # it's a str now: plain text, ready to send

# =====================================================================
# 2. JSON TEXT -> PYTHON  (json.loads)
# =====================================================================
model_reply = '{"tool": "get_weather", "input": {"city": "Chicago"}}'   # what a model's tool request looks like as raw text
call = json.loads(model_reply)                                          # parse the text into a real Python dict

print("\n2) JSON TEXT -> PYTHON (json.loads)")               # section title
print(f"   raw text  : {model_reply}")                       # before: just characters
print(f"   type now  : {type(call).__name__}")               # after: a dict
print(f"   city      : {call['input']['city']}")             # now we can dig into it like in Lesson 2

# =====================================================================
# 3. PATHS WITH pathlib
# =====================================================================
HERE = Path(__file__).parent                     # the folder this script is in: labs/m01_python
DATA_DIR = HERE / "data"                         # the / operator JOINS paths: labs/m01_python/data
DATA_DIR.mkdir(exist_ok=True)                    # create the folder; exist_ok=True = no error if it already exists
FILE = DATA_DIR / "conversation.json"            # full path of the file we will write

print("\n3) PATHS WITH pathlib")                 # section title
print(f"   this script folder : {HERE.name}")    # .name = just the last part of the path
print(f"   data folder exists : {DATA_DIR.exists()}")   # .exists() checks the disk -> True
print(f"   file name          : {FILE.name}")    # conversation.json
print(f"   file suffix        : {FILE.suffix}")  # .suffix = the extension -> .json

# =====================================================================
# 4. SAVE A CONVERSATION TO A FILE
# =====================================================================
messages = [                                                         # the same conversation shape as Lesson 2
    {"role": "user", "content": "What is the weather in Chicago?"},
    {"role": "assistant", "content": {"tool": "get_weather", "input": {"city": "Chicago"}}},
    {"role": "tool_result", "content": "39F, windy"},
]
FILE.write_text(json.dumps(messages, indent=2), encoding="utf-8")   # indent=2 = pretty, readable layout; utf-8 = safe for any language

print("\n4) SAVE TO A FILE")                                         # section title
print(f"   saved {len(messages)} messages -> {FILE.name}")           # how many turns we wrote
print(f"   file exists now : {FILE.exists()}")                       # proof it's on disk

# =====================================================================
# 5. LOAD IT BACK
# =====================================================================
loaded = json.loads(FILE.read_text(encoding="utf-8"))   # read the file's text, then parse the JSON into Python

print("\n5) LOAD IT BACK")                               # section title
print(f"   loaded type     : {type(loaded).__name__} of {len(loaded)} items")   # a list of 3 dicts
print(f"   same as saved?  : {loaded == messages}")      # == compares contents: True = nothing was lost
print(f"   first message   : {loaded[0]['content']}")    # read it like any list of dicts

# =====================================================================
# 6. CHANGE AND SAVE AGAIN (memory that survives a restart)
# =====================================================================
loaded.append({"role": "assistant", "content": "It is 39F and windy in Chicago."})   # add the final answer
FILE.write_text(json.dumps(loaded, indent=2), encoding="utf-8")                      # overwrite the file with 4 turns
reloaded = json.loads(FILE.read_text(encoding="utf-8"))                              # read it fresh from disk

print("\n6) CHANGE AND SAVE AGAIN")                       # section title
print(f"   messages on disk : {len(reloaded)}")           # 4 now
print(f"   last role        : {reloaded[-1]['role']}")    # the turn we just added

# =====================================================================
# 7. WHEN THE MODEL SENDS BAD JSON
# =====================================================================
bad_reply = "{'city': 'Chicago'}"                         # looks fine, but JSON does NOT allow single quotes

print("\n7) WHEN THE MODEL SENDS BAD JSON")               # section title
try:                                                      # try to parse something that might be broken
    json.loads(bad_reply)                                 # this raises JSONDecodeError
except json.JSONDecodeError as e:                         # catch exactly this error type
    print(f"   JSONDecodeError: {e}")                     # the message says WHAT is wrong and WHERE

# =====================================================================
# INTERVIEW SECTION: possible questions and model answers
# =====================================================================
# [NOVICE] Q1. What is JSON and why do LLM APIs use it?
#   A. A plain-text data format of objects, arrays, strings, numbers, true/false and null.
#      It's language-neutral and human-readable, so every API (Gemini, Claude, OpenAI) sends
#      requests and responses as JSON, and tool calls arrive as JSON too.
#
# [BEGINNER] Q2. json.dumps / json.loads vs json.dump / json.load?
#   A. The "s" versions work with STRINGS: dumps(obj) -> text, loads(text) -> obj.
#      The others work with open FILE objects: dump(obj, f), load(f).
#      With pathlib, write_text(json.dumps(...)) and json.loads(read_text()) is clear and common.
#
# [BEGINNER] Q3. What changes when Python data goes through JSON?
#   A. True/False/None become true/false/null; tuples become lists; dict keys become STRINGS
#      ({1: "a"} comes back as {"1": "a"}); sets and datetime objects can't be saved without
#      converting them first (TypeError: not JSON serializable).
#
# [INTERMEDIATE] Q4. Why pathlib instead of string paths?
#   A. Path objects join with /, work on Windows and Linux, and have methods for everything
#      (.exists, .mkdir, .read_text, .glob). [OLD] os.path.join(a, b) and string concatenation
#      still work, but pathlib (Python 3.4+) is the modern standard.
#
# [INTERMEDIATE] Q5. Why pass encoding="utf-8" every time?
#   A. Without it, Python on Windows may use a legacy code page, and non-English text
#      (Hindi, emoji, accents) gets corrupted or crashes. PEP 686 makes UTF-8 mode the default
#      starting in Python 3.15; on 3.13, being explicit is the safe habit.
#
# [INTERMEDIATE] Q6. Why Path(__file__).parent instead of just "data/conversation.json"?
#   A. A relative path is resolved from the folder you RUN the command in (the current working
#      directory), so the same script breaks when run from a different folder. __file__ anchors
#      the path to the script's own location.
#
# [ADVANCED] Q7. The model returns invalid JSON for a tool call. What do you do?
#   A. First prevent it: use the provider's structured output (for Gemini, set response_mime_type
#      to application/json with a response_schema) or function calling, which return
#      schema-shaped data. Then defend: catch JSONDecodeError, validate with Pydantic, and on
#      failure send the error back to the model and retry once or twice.
#      [OLD] Asking for JSON in the prompt and pulling it out with regex was common in 2023;
#      structured outputs replaced it.
#
# [ADVANCED] Q8. Your agent saves its transcript after every step. What can go wrong, and how do you fix it?
#   A. A crash halfway through write_text can leave a half-written, corrupt file. Write to a temp
#      file and then rename it over the real one (atomic replace). For append-only logs use JSONL
#      (one JSON object per line), so each step is a single append and a crash loses at most one line.
#
# [STAFF] Q9. How would you persist agent state for thousands of users in production?
#   A. Use a database (Postgres, or a durable workflow engine), not local files. Key each run by
#      run_id and user, add a schema "version" field so old transcripts still load after changes,
#      scrub secrets and personal data before storing, set retention and deletion rules, and keep
#      transcripts replayable for debugging and evals.
#
# CRUX TO REMEMBER: dumps = Python -> text, loads = text -> Python; pathlib for every path;
#                   always utf-8; never trust model JSON until it parses and validates.