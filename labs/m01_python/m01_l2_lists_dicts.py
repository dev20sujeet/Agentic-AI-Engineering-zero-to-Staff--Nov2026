"""
uv run labs/m01_python/m01_l2_lists_dicts.py

=====================================================================
 M01 - L2 : Lists and dicts
=====================================================================

WHAT THIS LAB TEACHES
---------------------
Build and read an agent conversation by hand. Every chat with an LLM is
a LIST of DICTS:
    [ {"role": "user", "content": "..."}, {"role": "assistant", "content": "..."} ]

CONCEPTS IN PLAIN WORDS
-----------------------
1. LIST  [ ]
   An ORDERED row of items. You find an item by its POSITION (index).
   Index starts at 0. [-1] means "the last one".
   Everyday example: a numbered queue at the bank. Order matters.

2. DICT  { }
   A set of KEY -> VALUE pairs. You find a value by its NAME (key), not position.
   Everyday example: a contact card. You look up "phone", not "line 3".

3. LIST OF DICTS
   A list where every item is a dict. This is exactly an agent conversation:
   the list keeps the ORDER of turns; each dict NAMES the parts of one turn.

4. NESTED DATA
   A dict inside a dict inside a list. You dig in one level at a time:
   messages[1]["content"]["input"]["city"]

5. LIST COMPREHENSION
   A one-line loop that builds a new list:
   [m["role"] for m in messages]   ->  ['user', 'assistant', ...]

6. SAME LIST, TWO NAMES (aliasing)
   b = a does NOT copy a list. Both names point to ONE list.
   Use a.copy() when you need a separate one.

WHY THIS MATTERS FOR AGENTS
---------------------------
The model remembers nothing. YOUR list of dicts is the agent's memory, and
you send the whole list on every call. Reading it, filtering it and digging
into nested tool requests is daily agent work.

HOW TO RUN
----------
  uv run labs/m01_python/m01_l2_lists_dicts.py
"""

# =====================================================================
# 1. LISTS: an ordered row of items
# =====================================================================
tools = ["get_weather", "add", "search_docs"]         # a list of 3 tool names, in order

print("1) LISTS")                                     # section title
print(f"   tools          = {tools}")                 # print the whole list
print(f"   first  [0]     = {tools[0]}")              # [0] = first item (counting starts at 0)
print(f"   last   [-1]    = {tools[-1]}")             # [-1] = last item, whatever the length
print(f"   count  len()   = {len(tools)}")            # len() = how many items are in the list
tools.append("read_file")                             # .append() adds one item to the END of the list
print(f"   after append   = {tools}")                 # now 4 items
print(f"   'add' in tools = {'add' in tools}")        # 'in' checks membership -> True or False

# =====================================================================
# 2. DICTS: key -> value pairs, looked up by name
# =====================================================================
message = {"role": "user", "content": "What is the weather in Chicago?"}   # one chat message as a dict

print("\n2) DICTS")                                                        # section title
print(f"   message              = {message}")                              # print the whole dict
print(f"   message['role']      = {message['role']}")                      # ['role'] gets the value for key "role"
print(f"   .get('name', 'n/a')  = {message.get('name', 'n/a')}")           # .get() returns a default instead of crashing if the key is missing
message["timestamp"] = "2026-11-26 14:40"                                  # assigning to a new key ADDS it to the dict
print(f"   keys after adding    = {list(message.keys())}")                 # .keys() lists all key names; list() makes it printable
for key, value in message.items():                                         # .items() gives (key, value) pairs to loop over
    print(f"   {key:<10}-> {value}")                                       # :<10 pads the key to 10 characters so arrows line up

# =====================================================================
# 3. A CONVERSATION = LIST OF DICTS (built by hand, turn by turn)
# =====================================================================
messages = []                                                              # start with an empty list: no turns yet
messages.append({"role": "user",                                           # turn 1: the user asks a question
                 "content": "What is the weather in Chicago?"})
messages.append({"role": "assistant",                                      # turn 2: the model asks for a tool...
                 "content": {"tool": "get_weather",                        # ...content is itself a dict (nested)
                             "input": {"city": "Chicago"}}})               # ...and input is a dict inside that dict
messages.append({"role": "tool_result",                                    # turn 3: YOUR code ran the tool, this is the result
                 "content": "39F, windy"})
messages.append({"role": "assistant",                                      # turn 4: the model gives the final answer
                 "content": "It is 39F and windy in Chicago."})

print("\n3) A CONVERSATION = LIST OF DICTS")                               # section title
for i, m in enumerate(messages, start=1):                                  # visit each turn with a number starting at 1
    print(f"   {i}. {m['role']:<12} {m['content']}")                       # role padded to 12 chars, then the content

# =====================================================================
# 4. DIG INTO NESTED DATA: one level at a time
# =====================================================================
tool_request = messages[1]["content"]                                      # level 1: turn #2 (index 1), its "content" dict

print("\n4) DIG INTO NESTED DATA")                                         # section title
print(f"   tool request = {tool_request}")                                 # the whole nested dict
print(f"   tool name    = {tool_request['tool']}")                         # level 2: the "tool" key
print(f"   city         = {tool_request['input']['city']}")                # level 3: "input" dict, then its "city" key

# =====================================================================
# 5. READ THE WHOLE CONVERSATION: comprehensions and helpers
# =====================================================================
roles = [m["role"] for m in messages]                                      # comprehension: take the role of every message
results = [m["content"] for m in messages if m["role"] == "tool_result"]   # comprehension with a filter: only tool results
last = messages[-1]                                                        # the most recent turn

print("\n5) READ THE WHOLE CONVERSATION")                                  # section title
print(f"   all roles      = {roles}")                                      # the order of speakers
print(f"   tool results   = {results}")                                    # only what tools returned
print(f"   assistant msgs = {roles.count('assistant')}")                   # .count() = how many times a value appears
print(f"   final answer   = {last['content']}")                            # content of the last turn

# =====================================================================
# 6. SAME LIST TRAP: '=' does NOT copy a list
# =====================================================================
same = messages                                                            # NOT a copy: a second name for the SAME list
backup = messages.copy()                                                   # a real (shallow) copy: a separate list
messages.append({"role": "user", "content": "Thanks!"})                    # change the ORIGINAL list

print("\n6) SAME LIST TRAP")                                               # section title
print(f"   len(messages) = {len(messages)}")                               # 5: we just added one
print(f"   len(same)     = {len(same)}   <- changed too! same list, two names")   # 5: 'same' IS 'messages'
print(f"   len(backup)   = {len(backup)}   <- real copy, unchanged")              # 4: the copy was taken before the append

# =====================================================================
# INTERVIEW SECTION: possible questions and model answers
# =====================================================================
# [NOVICE] Q1. What is the difference between a list and a dict?
#   A. A list is ORDERED and accessed by position: tools[0].
#      A dict maps KEYS to values and is accessed by name: message["role"].
#      Use a list when order matters (conversation turns), a dict when names matter (fields of one turn).
#
# [BEGINNER] Q2. Why is an LLM conversation a list of dicts?
#   A. The list keeps the ORDER of turns, which the model needs to follow the conversation.
#      Each dict NAMES the parts of one turn (role, content). Every provider uses this shape,
#      with small differences: Claude uses roles "user"/"assistant" with "content";
#      Gemini uses roles "user"/"model" with a "parts" list. Same idea, different field names.
#
# [BEGINNER] Q3. d["key"] vs d.get("key")?
#   A. d["key"] raises KeyError if the key is missing and stops the program.
#      d.get("key", default) returns the default instead. Use [] when the key MUST exist
#      (so a bug fails loudly), and .get() for optional fields in API responses.
#
# [INTERMEDIATE] Q4. What does `same = messages` do? How do you really copy a list?
#   A. It creates a second NAME for the SAME list (aliasing), so changes show in both.
#      messages.copy() or list(messages) makes a SHALLOW copy: a new list, but the dicts
#      inside are still shared. copy.deepcopy(messages) copies the nested dicts too.
#      Agent bug example: you "save" history before a retry, mutate it, and the saved one changes too.
#
# [INTERMEDIATE] Q5. What is a list comprehension, and when would you NOT use one?
#   A. A one-line loop that builds a list: [m["role"] for m in messages if ...].
#      Don't use one when the logic needs several steps, side effects or error handling;
#      a normal for-loop is clearer there.
#
# [INTERMEDIATE] Q6. Do dicts keep their order?
#   A. Yes, since Python 3.7 dicts keep insertion order (a language guarantee).
#      [OLD] Before 3.7 order was not guaranteed and code used collections.OrderedDict.
#
# [ADVANCED] Q7. Why is the agent's tool registry a dict (TOOLS[name]) and not a list?
#   A. Looking up a key in a dict takes O(1) time on average (a hash lookup), whatever the size.
#      Searching a list with `in` or a loop is O(n). A dict also maps the model's tool NAME
#      straight to the function: TOOLS["get_weather"](**args).
#
# [ADVANCED] Q8. The messages list grows every turn. Why is that a problem?
#   A. You resend the whole list on every call, so cost and latency grow each turn, and
#      very long contexts lower recall (context rot). Fixes: trim old turns, summarize
#      (compaction), clear old tool results, and cache the stable prefix (Modules 10 and 19).
#
# [STAFF] Q9. In a large codebase, would you pass raw dicts like these everywhere?
#   A. No. Raw dicts let typos and missing fields through silently and leak one provider's
#      format into all your code. Use typed models (Pydantic, Lesson 6) at the boundaries,
#      plus an adapter layer that converts your internal message type to each provider's
#      format (assistant vs model, content vs parts). Then switching providers touches one file.
#
# CRUX TO REMEMBER: the list is the memory (order); each dict is one turn (names);
#                   nested dicts hold the tool request; '=' never copies.