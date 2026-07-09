"""OpenAI-compatible LLM client for MPM JSON scene generation."""

from __future__ import annotations

from mpm_json_config import LLM_API_KEY, LLM_BASE_URL, LLM_MAX_TOKENS, LLM_MODEL, LLM_TEMPERATURE


def ask_json(prompt: str, *, system: str, model: str | None = None, temperature: float | None = None) -> str:
    if not LLM_API_KEY:
        raise ValueError("LLM_API_KEY is empty. Set LLM_API_KEY or DASHSCOPE_API_KEY, or use --prompt-out/--response.")

    from openai import OpenAI

    client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
    resp = client.chat.completions.create(
        model=model or LLM_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        temperature=LLM_TEMPERATURE if temperature is None else temperature,
        max_tokens=LLM_MAX_TOKENS,
        response_format={"type": "json_object"},
    )
    return resp.choices[0].message.content
