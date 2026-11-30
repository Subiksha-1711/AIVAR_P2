
import os
from dotenv import load_dotenv
from groq import Groq


load_dotenv()


def generate_response(system_prompt, user_prompt, max_tokens=2048):

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing in .env file")

    if not model:
        raise ValueError("GROQ_MODEL is missing in .env file")

    client = Groq(
    api_key=api_key,
    timeout=60.0,
    max_retries=2
)

    response = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ],
    temperature=0.2,
    max_completion_tokens=max_tokens,
    reasoning_effort="low",
    include_reasoning=False
)

    choice = response.choices[0]

    result = choice.message.content

    if not result or not result.strip():
        raise ValueError(
            f"Groq returned an empty response. Finish reason: {choice.finish_reason}"
        )

    if choice.finish_reason == "length":
        result += "\n\n[WARNING: AI response was truncated because it reached the token limit.]"

    return result
