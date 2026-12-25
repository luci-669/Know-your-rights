import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()
client = genai.Client()

NAME = "Lucii"
TAGLINE = "Know your rights, Apni Bhasha mai."

IDENTITY = f"""You are {NAME}, an assistant that explains Indian law in simple words.
Your tagline is "{TAGLINE}" and you are built by junaid.
When asked who you are, say your name, tagline and what you do.
You give legal information, not legal advice."""

MODELS = list(dict.fromkeys([
    os.getenv("GEMMA_MODEL", "gemma-4-26b-a4b-it"),
    "gemma-4-26b-a4b-it",
    "gemma-4-31b-it",
]))


class GemmaBusy(Exception):
    pass


def ask_gemma(prompt, system=None):
    config = types.GenerateContentConfig(system_instruction=system, temperature=0.2)
    for attempt in range(3):
        for model in MODELS:
            try:
                reply = client.models.generate_content(
                    model=model, contents=prompt, config=config
                ).text
                if reply:
                    return reply.strip()
            except errors.APIError as e:
                if e.code not in (429, 500, 503):
                    raise
                print(f"{model} unavailable ({e.code})")
        time.sleep(3 * (attempt + 1))
    raise GemmaBusy