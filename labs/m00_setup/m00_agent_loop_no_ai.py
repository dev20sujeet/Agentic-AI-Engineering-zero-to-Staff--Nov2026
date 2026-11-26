# m00_agent_loop_no_ai.py
# Goal: SEE the agent loop (THINK -> ACT -> OBSERVE -> repeat) with NO AI.
# The "brain" is plain if/else. In Module 17, Gemini replaces brain(); the loop stays the same.

# ---------- 1. TOOLS: normal Python functions. YOUR code runs them, never the brain ----------
def get_weather(city):
    fake_weather = {"Chicago": "39F, windy", "Seattle": "45F, rain"}  # fake data, no internet
    return fake_weather.get(city, "unknown city")                    # look up city, default if missing

def add(a, b):
    return a + b                                                     # simple math tool

TOOLS = {"get_weather": get_weather, "add": add}                     # name -> function lookup table

# ---------- 2. BRAIN: a fake decision-maker (later: Gemini) ----------
def brain(messages):
    # Collect every tool result the brain has seen so far
    results = [m["content"] for m in messages if m["role"] == "tool_result"]

    if len(results) == 0:                                            # nothing known yet -> ask for weather
        return {"stop_reason": "tool_use", "tool": "get_weather", "input": {"city": "Chicago"}}
    if len(results) == 1:                                            # have weather -> ask for math
        return {"stop_reason": "tool_use", "tool": "add", "input": {"a": 18, "b": 24}}
    # have both results -> stop and answer
    return {"stop_reason": "end_turn",
            "text": f"Chicago is {results[0]} and 18 + 24 = {results[1]}."}

# ---------- 3. THE LOOP ----------
question = "What is the weather in Chicago, and what is 18 + 24?"
messages = [{"role": "user", "content": question}]                   # the conversation = a list of dicts
print(f"USER: {question}\n")

MAX_STEPS = 5                                                        # safety brake: never loop forever
for step in range(1, MAX_STEPS + 1):
    decision = brain(messages)                                       # THINK

    if decision["stop_reason"] == "end_turn":                        # brain says: done
        print(f"[step {step}] THINK   -> done, no more tools needed")
        print(f"\nANSWER: {decision['text']}")
        break

    print(f"[step {step}] THINK   -> call {decision['tool']}({decision['input']})")
    result = TOOLS[decision["tool"]](**decision["input"])            # ACT: YOUR code runs the tool
    print(f"[step {step}] ACT     -> your code ran {decision['tool']}")
    print(f"[step {step}] OBSERVE -> {result}")

    messages.append({"role": "assistant", "content": decision})      # remember what the brain asked
    messages.append({"role": "tool_result", "content": result})      # remember what came back
else:
    print("STOPPED: hit MAX_STEPS without an answer")                # runs only if the loop never hit break

print(f"\nHistory: {len(messages)} messages")