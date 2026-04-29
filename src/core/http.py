from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


DEFAULT_HEADERS = {
    "User-Agent": "saas-gap-agent/0.1 (+https://local.dev)",
    "Accept": "application/json",
}


class HttpError(RuntimeError):
    pass


def _build_ssl_context() -> ssl.SSLContext:
    try:
        import certifi  # type: ignore

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def get_json(
    url: str,
    params: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 15,
) -> Any:
    if params:
        query = urllib.parse.urlencode(params)
        separator = "&" if "?" in url else "?"
        url = f"{url}{separator}{query}"
    request = urllib.request.Request(url, headers={**DEFAULT_HEADERS, **(headers or {})})
    return _read_json(request, timeout)


def post_json(
    url: str,
    payload: dict[str, Any],
    headers: dict[str, str] | None = None,
    timeout: int = 20,
) -> Any:
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        headers={
            **DEFAULT_HEADERS,
            "Content-Type": "application/json",
            **(headers or {}),
        },
        method="POST",
    )
    return _read_json(request, timeout)


def get_text(
    url: str,
    params: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 15,
) -> str:
    if params:
        query = urllib.parse.urlencode(params)
        separator = "&" if "?" in url else "?"
        url = f"{url}{separator}{query}"
    request = urllib.request.Request(url, headers={**DEFAULT_HEADERS, **(headers or {})})
    context = _build_ssl_context() if request.full_url.startswith("https://") else None
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=context) as response:
            return response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        message = exc.read().decode("utf-8", errors="replace")
        raise HttpError(f"HTTP {exc.code} for {request.full_url}: {message}") from exc
    except urllib.error.URLError as exc:
        raise HttpError(f"Network error for {request.full_url}: {exc.reason}") from exc


def _read_json(request: urllib.request.Request, timeout: int) -> Any:
    context = _build_ssl_context() if request.full_url.startswith("https://") else None
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=context) as response:
            raw = response.read().decode("utf-8")
            if not raw.strip():
                return {}
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        message = exc.read().decode("utf-8", errors="replace")
        raise HttpError(f"HTTP {exc.code} for {request.full_url}: {message}") from exc
    except urllib.error.URLError as exc:
        raise HttpError(f"Network error for {request.full_url}: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise HttpError(f"Invalid JSON returned by {request.full_url}") from exc
