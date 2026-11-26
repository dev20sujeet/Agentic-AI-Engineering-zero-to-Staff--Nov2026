# m00_l3_check_key.py
# Goal: prove .env is loaded, WITHOUT ever printing the full key.

import os                                   # os lets Python read environment variables

key = os.getenv("GOOGLE_API_KEY", "")       # read the key; use "" if it's missing
model = os.getenv("GEMINI_MODEL", "")       # read the model name from .env too

print("Key loaded :", bool(key))            # True if the key is not empty
print("Starts with:", key[:4] + "...")      # only the first 4 characters, never the whole key
print("Length     :", len(key))             # a real key is a few dozen characters long
print("Model      :", model)                # should match what you put in .env