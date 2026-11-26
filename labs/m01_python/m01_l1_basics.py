"""
uv run labs/m01_python/m01_l1_basics.py
=====================================================================
 M01 - L1 : Values, loops, f-strings
=====================================================================

WHAT THIS LAB TEACHES
---------------------
The 5 building blocks that EVERY agent script is made of:
  values -> variables -> f-strings -> if/else -> loops

CONCEPTS IN PLAIN WORDS
-----------------------
1. VALUE + TYPE
   A value is one piece of data. Its TYPE says what kind of data it is.
     str   = text            "gemini-3.6-flash"   (model names, prompts, answers)
     int   = whole number    5                    (step limits, token counts)
     float = decimal number  0.30                 (prices, scores)
     bool  = True / False    False                (is the agent done?)
     None  = "nothing yet"   None                 (no error, no result yet)
   Everyday example: a shipping label has text (name), whole numbers
   (house number), decimals (weight) and a yes/no box (fragile?).

2. VARIABLE
   A name that points to a value:  max_steps = 5
   Think of a labeled jar: the label is the name, the contents are the value.

3. F-STRING
   A string with an f in front. Anything inside {curly braces} is
   replaced with its value:  f"Model: {model}"  ->  "Model: gemini-3.6-flash"
   It can also FORMAT numbers: 1,234   $0.000370   name=value

4. IF / ELIF / ELSE
   Make a decision: "IF this is true do A, ELSE IF that is true do B, ELSE do C".
   An agent uses this every step: did the model say "done" or "use a tool"?

5. LOOPS (for, range, enumerate, break)
   for      -> repeat the same code for each item in a list
   range    -> produce numbers 1, 2, 3 ... (used for step counters)
   enumerate-> give each item a number: (1, "search"), (2, "read") ...
   break    -> leave the loop early (the agent's "job done / emergency stop")

WHY THIS MATTERS FOR AGENTS
---------------------------
An agent is a loop (for + range) that makes decisions (if/else) about
values (stop_reason, tokens, cost) and prints what it does (f-strings).
That is all of today's lab.

HOW TO RUN
----------
  uv run labs/m01_python/m01_l1_basics.py
"""

# =====================================================================
# 1. VALUES: the 5 basic types you will see in agent code
# =====================================================================
model = "gemini-3.6-flash"   # str: text. The name of the model we will call later
max_steps = 5                # int: whole number. Max loop rounds before we force-stop
price_per_m = 0.30           # float: decimal. A MADE-UP price per 1 million tokens, for practice
is_done = False              # bool: True or False. Has the agent finished its job?
error = None                 # None: "nothing here yet". No error has happened

print("1) VALUES")                                               # section title so the output is easy to read
for value in [model, max_steps, price_per_m, is_done, error]:   # put the 5 values in a list and visit each one
    type_name = type(value).__name__                            # type(value) gives the type; .__name__ gives its name as text, e.g. "str"
    print(f"   {value!r:<20} -> {type_name}")                   # !r shows quotes around text; :<20 pads to 20 characters so columns line up

# =====================================================================
# 2. F-STRINGS: format numbers the way agent logs need them
# =====================================================================
input_tokens = 1234                                  # pretend our prompt used 1,234 tokens
cost = input_tokens / 1_000_000 * price_per_m        # tokens / 1 million * price. Underscores in 1_000_000 are just for readability

print("\n2) F-STRINGS")                              # \n = new line, adds a blank line before the title
print(f"   Model      : {model}")                    # {model} is replaced by the variable's value
print(f"   Tokens     : {input_tokens:,}")           # :, adds a thousands separator -> 1,234
print(f"   Cost       : ${cost:.6f}")                # :.6f shows 6 digits after the decimal point -> 0.000370
print(f"   Debug view : {input_tokens=}")            # = prints BOTH the name and the value -> input_tokens=1234

# =====================================================================
# 3. IF / ELIF / ELSE: how an agent loop decides what to do next
# =====================================================================
stop_reason = "tool_use"                             # pretend the model just replied "I want to use a tool"

print("\n3) IF / ELIF / ELSE")                       # section title
if stop_reason == "end_turn":                        # == compares two values. True only if they are exactly equal
    print(f"   {stop_reason=} -> agent finished, show the answer")   # runs only when the model says it is done
elif stop_reason == "tool_use":                      # elif = "else if": checked only if the first test was False
    print(f"   {stop_reason=} -> agent wants a tool, run it")        # runs when the model asks for a tool
else:                                                # else = none of the tests above were True
    print(f"   {stop_reason=} -> unexpected, log it")                # safety net for surprises, e.g. "max_tokens"

# =====================================================================
# 4. FOR + ENUMERATE: walk through a plan with step numbers
# =====================================================================
plan = ["search docs", "read page", "write answer"]   # a list (Lesson 2 goes deeper) of 3 tasks, in order

print("\n4) FOR + ENUMERATE")                         # section title
for i, task in enumerate(plan, start=1):              # enumerate gives pairs (1,"search docs"), (2,"read page")...; start=1 counts from 1, not 0
    print(f"   step {i}: {task}")                     # print the step number and the task text

# =====================================================================
# 5. RANGE + BREAK: the agent's safety brake
# =====================================================================
print("\n5) RANGE + BREAK")                           # section title
for step in range(1, max_steps + 1):                 # range(1, 6) gives 1,2,3,4,5. The end number is NOT included, hence +1
    if step == 3:                                    # pretend the task is finished at step 3
        print(f"   step {step}  <- task done, break")   # announce why we are stopping
        break                                        # leave the loop immediately; steps 4 and 5 never run
    print(f"   step {step}")                         # normal step (runs for steps 1 and 2)

# =====================================================================
# 6. FLOAT SURPRISE: why costs and scores need rounding
# =====================================================================
total = 0.1 + 0.2                                    # computers store decimals in binary, so tiny errors appear

print("\n6) FLOAT SURPRISE")                         # section title
print(f"   0.1 + 0.2        = {total}")              # shows 0.30000000000000004, not 0.3
print(f"   0.1 + 0.2 == 0.3 ? {total == 0.3}")       # False! Never compare floats with == directly
print(f"   rounded          = {round(total, 2)}")    # round(value, 2) keeps 2 decimals -> 0.3

# =====================================================================
# INTERVIEW SECTION: possible questions and model answers
# =====================================================================
# [NOVICE] Q1. What basic types does Python have, and where do they show up in agent code?
#   A. str (prompts, model names, answers), int (token counts, step limits),
#      float (cost, similarity scores), bool (done / not done), None (no result yet).
#      Every API response an agent reads is built from these, inside lists and dicts.
#
# [BEGINNER] Q2. What is the difference between None, False, 0 and "" ?
#   A. All four are "falsy" (an `if` treats them as False), but they MEAN different things:
#      None = no value at all, False = an explicit no, 0 = the number zero, "" = empty text.
#      Agent bug example: `if not key:` cannot tell "key missing" (None) from "key empty" ("").
#      Use `if key is None:` when you need to know which one it is.
#
# [BEGINNER] Q3. Why use f-strings instead of + or % or .format()?
#   A. f-strings are the most readable and also the fastest: f"{tokens:,} tokens".
#      [OLD] "%d tokens" % tokens and "{} tokens".format(tokens) still work,
#      but f-strings (Python 3.6+) replaced them as the modern default.
#
# [INTERMEDIATE] Q4. What does f"{x=}" do?
#   A. It prints the variable's name AND its value, e.g. input_tokens=1234 (Python 3.8+).
#      It is the fastest way to debug what is flowing through an agent loop.
#
# [INTERMEDIATE] Q5. Why is 0.1 + 0.2 not equal to 0.3, and how do you handle money or token costs?
#   A. Floats are stored in binary, which cannot represent 0.1 exactly, so tiny errors appear.
#      For display, use round() or :.6f. To compare, use math.isclose(a, b).
#      For real billing, use decimal.Decimal or count costs in integer micro-units.
#
# [INTERMEDIATE] Q6. Why does range(1, 6) stop at 5?
#   A. The end of range is EXCLUSIVE. range(1, max_steps + 1) gives exactly max_steps rounds.
#      Off-by-one errors here make an agent run one step too many or too few.
#
# [ADVANCED] Q7. How do you guarantee an agent loop always ends?
#   A. Bound it: `for step in range(MAX_STEPS)` instead of `while True`, `break` when
#      the model says end_turn, and also stop on a token or cost budget and a timeout.
#      A loop with no bound is how an agent burns money overnight.
#
# [STAFF] Q8. You use print() while learning. What do you use in a production agent, and why?
#   A. Structured logging (JSON log lines or OpenTelemetry traces) with fields such as
#      run_id, step, tool name, tokens, cost, latency and stop_reason. This makes every
#      run searchable, measurable and replayable. print() has no levels, no fields and
#      no correlation across steps, so it doesn't scale beyond learning and debugging.
#
# CRUX TO REMEMBER: an agent is a BOUNDED loop that makes DECISIONS about VALUES
#                   and LOGS every step clearly.