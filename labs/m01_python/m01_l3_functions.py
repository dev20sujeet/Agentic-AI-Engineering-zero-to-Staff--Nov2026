# RUN: uv run labs/m01_python/m01_l3_functions.py
"""
=====================================================================
 M01 - L3 : Functions and **kwargs
=====================================================================

WHAT THIS LAB TEACHES
---------------------
How an agent runs a tool the model asked for:
    TOOLS[name](**args)
By the end you can read that line and explain every symbol in it.

CONCEPTS IN PLAIN WORDS
-----------------------
1. FUNCTION
   A named, reusable block of code. You give it inputs, it gives back an output.
   Everyday example: a coffee machine. Input: "latte". Output: a latte.
   In agents, every TOOL is just a normal Python function.

2. PARAMETER vs ARGUMENT
   Parameter = the input's NAME in the definition:   def get_weather(city)
   Argument  = the actual VALUE you pass in:         get_weather("Chicago")

3. POSITIONAL vs KEYWORD arguments
   Positional: matched by order    add(18, 24)
   Keyword   : matched by name     add(a=18, b=24)   <- clearer, order doesn't matter

4. DEFAULT VALUE
   A parameter that has a fallback value if you don't pass one:
   def search_docs(query, top_k=3)

5. RETURN vs PRINT
   return -> hands a value BACK to your code (you can store and use it)
   print  -> only shows text on screen (your code gets None back)
   Tools must RETURN, because the agent sends the result back to the model.

6. ** (double star)
   In a CALL       : func(**my_dict) unpacks a dict into keyword arguments
                     add(**{"a": 10, "b": 5})  is the same as  add(a=10, b=5)
   In a DEFINITION : def f(**kwargs) collects extra keyword args into a dict

7. FUNCTIONS ARE VALUES
   You can store a function in a dict and call it later:
   TOOLS = {"add": add}  ->  TOOLS["add"](a=1, b=2)

WHY THIS MATTERS FOR AGENTS
---------------------------
The model replies with a tool NAME and a dict of INPUTS, e.g.
    {"tool": "get_weather", "input": {"city": "Chicago"}}
Your code looks the name up in TOOLS and unpacks the inputs with **.
That single line is how a model's request becomes real action.

HOW TO RUN
----------
  uv run labs/m01_python/m01_l3_functions.py
"""

# =====================================================================
# 1. DEFINE AND CALL a function
# =====================================================================
def get_weather(city: str) -> str:                                    # def = define. city: str = a text input. -> str = returns text
    """Return fake weather for a city."""                             # docstring: a one-line description (models read these too, later)
    fake_weather = {"Chicago": "39F, windy", "Seattle": "45F, rain"}  # fake data so no internet is needed
    return fake_weather.get(city, "unknown city")                     # hand the result BACK; default if the city isn't known

print("1) DEFINE AND CALL")                                           # section title
print(f"   positional : {get_weather('Chicago')}")                    # matched by order: 'Chicago' goes into city
print(f"   keyword    : {get_weather(city='Seattle')}")               # matched by name: city='Seattle'
print(f"   unknown    : {get_weather('Paris')}")                      # not in the dict -> the default value

# =====================================================================
# 2. DEFAULT VALUES: optional inputs
# =====================================================================
def search_docs(query: str, top_k: int = 3) -> list[str]:             # top_k = 3 unless the caller says otherwise
    """Pretend to search documents and return the top_k matches."""  # docstring
    return [f"{query}_doc_{i}" for i in range(1, top_k + 1)]          # build fake result names: query_doc_1, query_doc_2 ...

print("\n2) DEFAULT VALUES")                                          # section title
print(f"   search_docs('uv')          -> {search_docs('uv')}")        # top_k not given -> default 3
print(f"   search_docs('uv', top_k=1) -> {search_docs('uv', top_k=1)}")   # top_k given -> overrides the default

# =====================================================================
# 3. RETURN vs PRINT: tools must RETURN
# =====================================================================
def add(a: int, b: int) -> int:                                       # a tool that RETURNS its answer
    """Add two numbers."""                                            # docstring
    return a + b                                                      # the caller receives this value

def add_and_print(a, b):                                              # a "bad tool" that only PRINTS
    print(f"   (inside) {a} + {b} = {a + b}")                         # shows the answer on screen, but gives nothing back

print("\n3) RETURN vs PRINT")                                         # section title
total = add(18, 24)                                                   # store the returned value in a variable
print(f"   add returned        : {total}")                            # 42: we can use it
nothing = add_and_print(18, 24)                                       # this prints inside the function...
print(f"   add_and_print gave  : {nothing}")                          # ...but returns None, so the agent would get nothing

# =====================================================================
# 4. ** IN A CALL: unpack a dict into keyword arguments
# =====================================================================
args = {"a": 10, "b": 5}                                              # inputs as a dict, the way a model sends them

print("\n4) ** UNPACKS A DICT INTO ARGUMENTS")                        # section title
print(f"   args          = {args}")                                   # show the dict
print(f"   add(**args)   = {add(**args)}")                            # ** turns {"a":10,"b":5} into add(a=10, b=5) -> 15

# =====================================================================
# 5. **kwargs IN A DEFINITION: collect any extra keyword arguments
# =====================================================================
def log_step(step: int, **details) -> None:                           # **details gathers every extra keyword arg into a dict
    """Print one agent step with any extra details."""                # docstring
    print(f"   step {step} details={details}")                        # details is a normal dict
    for key, value in details.items():                                # loop over the collected pairs
        print(f"      {key} = {value}")                               # print each one on its own line

print("\n5) **kwargs COLLECTS EXTRA KEYWORD ARGS")                    # section title
log_step(1, tool="get_weather", tokens=120)                           # two extras -> details = {'tool': ..., 'tokens': 120}
log_step(2)                                                           # no extras -> details = {} (an empty dict)

# =====================================================================
# 6. THE AGENT PATTERN: TOOLS[name](**args)
# =====================================================================
TOOLS = {                                                             # the tool registry: name -> function (no brackets = not called yet)
    "get_weather": get_weather,
    "add": add,
    "search_docs": search_docs,
}

def run_tool(tool_call: dict) -> str:                                 # takes ONE tool request from the model
    """Look up the tool by name and call it with the model's inputs."""   # docstring
    name = tool_call["tool"]                                          # which tool the model wants
    args = tool_call["input"]                                         # the inputs it wants to pass (a dict)
    if name not in TOOLS:                                             # the model asked for a tool we don't have
        return f"ERROR: unknown tool '{name}'"                        # return an error MESSAGE instead of crashing
    func = TOOLS[name]                                                # look up the actual function object
    result = func(**args)                                             # unpack inputs and CALL it (this is the key line)
    return str(result)                                                # tool results go back to the model as text

tool_calls = [                                                        # pretend the model sent these four requests
    {"tool": "get_weather", "input": {"city": "Chicago"}},
    {"tool": "add",         "input": {"a": 18, "b": 24}},
    {"tool": "search_docs", "input": {"query": "agents", "top_k": 2}},
    {"tool": "send_email",  "input": {"to": "boss"}},                 # not in TOOLS: the model made it up
]

print("\n6) THE AGENT PATTERN: TOOLS[name](**args)")                  # section title
for call in tool_calls:                                               # handle each request in order
    print(f"   {call['tool']:<12} {call['input']} -> {run_tool(call)}")   # name, inputs, and what the tool returned

# =====================================================================
# 7. WHEN THE MODEL SENDS A WRONG ARGUMENT NAME
# =====================================================================
bad_call = {"tool": "get_weather", "input": {"town": "Chicago"}}      # the model said "town", but the function expects "city"

print("\n7) WHEN THE MODEL SENDS A WRONG ARGUMENT")                   # section title
try:                                                                  # try: run code that might fail (Lesson 5 goes deeper)
    run_tool(bad_call)                                                # this raises TypeError inside func(**args)
except TypeError as e:                                                # catch that specific kind of error
    print(f"   TypeError: {e}")                                       # print Python's message instead of crashing

# =====================================================================
# INTERVIEW SECTION: possible questions and model answers
# =====================================================================
# [NOVICE] Q1. What is a function, and why are agent tools functions?
#   A. A named, reusable block of code that takes inputs and returns an output.
#      A tool is just a function your code exposes to the model: the model picks the
#      name and the inputs, and YOUR code calls the function. The model never runs it.
#
# [BEGINNER] Q2. Parameter vs argument? Positional vs keyword?
#   A. A parameter is the name in the definition (city); an argument is the value passed ("Chicago").
#      Positional args match by order; keyword args match by name (city="Chicago").
#      Model tool inputs are always keyword-style, because they arrive as a dict of name -> value.
#
# [BEGINNER] Q3. What is the difference between return and print in a tool?
#   A. return hands the value back to the caller; print only shows text and the function returns None.
#      A tool that only prints gives the agent nothing to send back to the model.
#
# [INTERMEDIATE] Q4. Explain *args and **kwargs, and ** in a call.
#   A. In a definition, *args collects extra positional args into a tuple and **kwargs collects
#      extra keyword args into a dict. In a call, *list unpacks into positional args and
#      **dict unpacks into keyword args. TOOLS[name](**args) is the call form.
#
# [INTERMEDIATE] Q5. What is the mutable default argument trap?
#   A. def f(items=[]) creates the list ONCE, when the function is defined, and every call
#      shares it, so data leaks between calls. Use def f(items=None) and set items = [] inside.
#      Agent bug example: a tool's default "history" list keeps growing across users.
#
# [INTERMEDIATE] Q6. Do type hints like city: str stop wrong types at runtime?
#   A. No. Python ignores hints at runtime; they're for readers, editors and checkers
#      (mypy, pyright). To ENFORCE types at runtime, validate with Pydantic (Lesson 6).
#
# [ADVANCED] Q7. The model calls a tool that doesn't exist, or sends a wrong argument. What do you do?
#   A. Never crash the loop. Check the name against the registry, catch TypeError and validation
#      errors, and RETURN the error to the model as the tool result. It can then correct itself
#      and retry. Also log it: a frequent bad call means the tool's description or schema is unclear.
#
# [ADVANCED] Q8. How does the model know a tool's name and parameters?
#   A. You send a declaration: name, description and a JSON schema of the parameters.
#      Function signatures and docstrings are a natural source for these, and the google-genai
#      SDK can build the declaration from a Python function's signature and docstring for you.
#      Good descriptions decide whether the model picks the right tool.
#
# [STAFF] Q9. What security rules apply to TOOLS[name](**args)?
#   A. Use an explicit ALLOWLIST registry. Never eval(), getattr() or import using a name the model
#      gave you, since that lets the model run any code. Validate every argument against a schema,
#      give each tool the least privilege it needs, add timeouts, and require human approval for
#      destructive or irreversible tools (send, delete, pay). Treat model output as untrusted input.
#
# CRUX TO REMEMBER: tools are plain functions; the registry maps names to them; ** unpacks the
#                   model's input dict; errors go BACK to the model, never crash the loop.