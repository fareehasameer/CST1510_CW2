"""
CONVERSATION HISTORY
=======================
The API is stateless - it remembers nothing between calls unless YOU send
the whole conversation back, every time.
Run:  python 02_conversation_history.py
(needs AI_API_KEY to actually call the API - the shape is correct either way)
"""

import os

messages = [
    {"role": "system", "content": "You are a concise ops assistant."},
]


def ask(client, user_text):
    """Append the user's message, call the API, append the reply, return it."""
    messages.append({"role": "user", "content": user_text})

    response = client.chat.completions.create(model="gpt-4o-mini", messages=messages)
    reply = response.choices[0].message.content

    # THIS line is why the next call "remembers" this one - without it,
    # every question would be asked with no memory of what came before.
    messages.append({"role": "assistant", "content": reply})

    return reply


api_key = os.environ.get("AI_API_KEY")
if api_key is None:
    print("No AI_API_KEY set - here is the shape without calling it:")
    print("messages starts as:", messages)
    print("each ask() call appends a user message, then the reply, in order")
else:
    from openai import OpenAI
    client = OpenAI(api_key=api_key)

    print(ask(client, "In one word, what is 2+2?"))
    print(ask(client, "Now double that number."))     # only works BECAUSE
                                                          # of the history above
    print(messages)     # the whole conversation, growing with every turn


# --- TRY IT ------------------------------------------------------------------
# 1. If you have a key, ask a follow-up question that only makes sense
#    given the previous answer, and confirm it works.
# 2. Explain, in one sentence, why the assistant's reply must be added back
#    into messages, not just printed and discarded.
# 3. What would happen to a multi-turn conversation if you forgot the
#    "messages.append(...)" line for the assistant's reply?
