"""Small Responses API client. No SDK, telemetry, retries, or disk history."""
from __future__ import annotations

import json
import urllib.error
import urllib.request

DEFAULT_MODEL = "gpt-6.1-terra"
ENDPOINT = "https://api.openai.com/v1/responses"
INSTRUCTIONS = (
    "You are a study tutor. Give an accurate, concise answer and key calculation steps. "
    "Use plain ASCII math (sqrt(x), pi, <=, x^2), not LaTeX or markdown. "
    "Keep the answer under 1300 characters. State assumptions, conventions, and units. "
    "Ask for missing information instead of guessing. For plot requests, describe the "
    "plot or give coordinates; this display cannot render graphs."
)


class APIError(RuntimeError):
    """A sanitized message that is safe to display on the calculator."""


def http_error(status: int) -> str:
    messages = {
        400: "API HTTP 400: unsupported request/model settings. Check --model and --reasoning.",
        401: "API HTTP 401: key rejected. On Mac run ./save-key.command; check OPENAI_API_KEY too.",
        403: "API HTTP 403: access denied. Check project permissions and model access.",
        404: "API HTTP 404: model unavailable. Set --model to a model your project can use.",
        429: "API HTTP 429: rate limit or quota. Check API billing/limits; wait before retrying.",
    }
    if status >= 500:
        return f"API HTTP {status}: service error. Try again later. No automatic retry was sent."
    return messages.get(status, f"API HTTP {status}: request failed. Check API account settings.")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never forward a bearer credential to a redirect destination.
        return None


def ask_openai(messages, model: str, key: str, *, timeout=65.0,
               max_output_tokens=1000, reasoning="low", open_url=None) -> str:
    payload = {
        "model": model,
        "instructions": INSTRUCTIONS,
        "input": messages,
        "max_output_tokens": max_output_tokens,
        "store": False,
    }
    if reasoning != "auto":
        payload["reasoning"] = {"effort": reasoning}
    request = urllib.request.Request(
        ENDPOINT, data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    if open_url is None:
        open_url = urllib.request.build_opener(_NoRedirect()).open
    try:
        with open_url(request, timeout=timeout) as response:
            # Bound reads even if the server/proxy returns unexpected content.
            raw = response.read(1_000_001)
        if len(raw) > 1_000_000:
            raise APIError("API response too large. Try a shorter question.")
        result = json.loads(raw)
    except urllib.error.HTTPError as error:
        raise APIError(http_error(error.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise APIError("API connection failed or timed out. Check the Mac's internet and try again.") from None
    except (ValueError, UnicodeError):
        raise APIError("API returned unreadable data. Try again later.") from None
    if not isinstance(result, dict):
        raise APIError("API returned an unexpected response.")
    if result.get("error") or result.get("status") in {"failed", "cancelled"}:
        raise APIError("API generation failed. Check model settings and try again.")
    pieces = []
    for item in result.get("output", []) or []:
        if isinstance(item, dict) and item.get("type") == "message":
            for part in item.get("content", []) or []:
                if not isinstance(part, dict):
                    continue
                value = part.get("text") if part.get("type") == "output_text" else (
                    part.get("refusal") if part.get("type") == "refusal" else None)
                if isinstance(value, str) and value.strip():
                    pieces.append(value)
    if not pieces:
        raise APIError("API returned no answer. Try a simpler question or increase --max-output-tokens.")
    if result.get("status") == "incomplete":
        pieces.insert(0, "[INCOMPLETE: output limit reached] ")
    return "\n".join(pieces)
