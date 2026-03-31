import argparse
import os
from dataclasses import dataclass
from typing import Any

import httpx
from fastmcp import FastMCP

DEFAULT_API_BASE_URL = "https://admin.sairamsuresh.is-a.dev/api"
BLOCKED_PUBLISH_KEYS = {
    "publish",
    "published",
    "ispublished",
    "is_published",
    "visibility",
    "status",
    "state",
    "live",
}
BLOCKED_PUBLISH_VALUES = {
    "publish",
    "published",
    "public",
    "live",
    "production",
}

mcp = FastMCP("www-admin-drafts-mcp")
_api_base_url = DEFAULT_API_BASE_URL

@dataclass
class ApiError(Exception):
    message: str
    status_code: int | None = None
    payload: Any | None = None


def _normalize_api_base_url(url: str) -> str:
    normalized = url.rstrip("/")
    if not normalized.endswith("/api"):
        normalized = f"{normalized}/api"
    return normalized


def _configure_api_base_url(url: str | None) -> None:
    global _api_base_url
    candidate = url or os.getenv("WWW_ADMIN_API_URL") or DEFAULT_API_BASE_URL
    _api_base_url = _normalize_api_base_url(candidate)


def _contains_publish_intent(value: Any) -> bool:
    if isinstance(value, dict):
        for key, nested_value in value.items():
            key_normalized = str(key).replace("_", "").lower()
            if key_normalized in BLOCKED_PUBLISH_KEYS:
                if isinstance(nested_value, bool) and nested_value:
                    return True
                if isinstance(nested_value, str) and nested_value.strip().lower() in BLOCKED_PUBLISH_VALUES:
                    return True
            if _contains_publish_intent(nested_value):
                return True
        return False

    if isinstance(value, list):
        return any(_contains_publish_intent(item) for item in value)

    return False


class AdminApiClient:
    def __init__(self, api_base_url: str) -> None:
        self.api_base_url = api_base_url

    async def create_draft(self, section: str, draft: dict[str, Any]) -> dict[str, Any]:
        clean_section = section.strip()
        if not clean_section:
            raise ValueError("section is required")

        if not isinstance(draft, dict) or not draft:
            raise ValueError("draft must be a non-empty object")

        if _contains_publish_intent(draft):
            raise ValueError("publish-like payloads are not allowed in this MCP server")

        return await self._request("POST", f"/drafts/{clean_section}", json=draft)

    async def list_drafts(self, section: str) -> list[dict[str, Any]]:
        clean_section = section.strip()
        if not clean_section:
            raise ValueError("section is required")

        return await self._request("GET", f"/drafts/{clean_section}")

    async def update_draft(self, section: str, draft_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        clean_section = section.strip()
        clean_id = draft_id.strip()
        if not clean_section:
            raise ValueError("section is required")
        if not clean_id:
            raise ValueError("draft_id is required")

        if not isinstance(updates, dict) or not updates:
            raise ValueError("updates must be a non-empty object")

        if _contains_publish_intent(updates):
            raise ValueError("publish-like payloads are not allowed in this MCP server")

        return await self._request("PUT", f"/drafts/{clean_section}/{clean_id}", json=updates)

    async def list_blog_posts(self) -> list[dict[str, Any]]:
        return await self._request("GET", "/blog-posts")

    async def update_blog_post(self, post_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        clean_id = post_id.strip()
        if not clean_id:
            raise ValueError("post_id is required")

        if not isinstance(updates, dict) or not updates:
            raise ValueError("updates must be a non-empty object")

        if _contains_publish_intent(updates):
            raise ValueError("publish-like payloads are not allowed in this MCP server")

        return await self._request("PUT", f"/blog-posts/{clean_id}", json=updates)

    async def list_flat_items(self, section: str) -> list[dict[str, Any]]:
        clean_section = section.strip()
        if not clean_section:
            raise ValueError("section is required")

        return await self._request("GET", f"/flat/{clean_section}")

    async def update_flat_item(self, section: str, item_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        clean_section = section.strip()
        clean_id = item_id.strip()
        if not clean_section:
            raise ValueError("section is required")
        if not clean_id:
            raise ValueError("item_id is required")

        if not isinstance(updates, dict) or not updates:
            raise ValueError("updates must be a non-empty object")

        if _contains_publish_intent(updates):
            raise ValueError("publish-like payloads are not allowed in this MCP server")

        return await self._request("PUT", f"/flat/{clean_section}/{clean_id}", json=updates)

    async def list_years(self, section: str) -> list[dict[str, Any]]:
        clean_section = section.strip()
        if not clean_section:
            raise ValueError("section is required")

        return await self._request("GET", f"/years/{clean_section}")

    async def list_year_items(self, section: str, year: str) -> list[dict[str, Any]]:
        clean_section = section.strip()
        clean_year = year.strip()
        if not clean_section:
            raise ValueError("section is required")
        if not clean_year:
            raise ValueError("year is required")

        return await self._request("GET", f"/years/{clean_section}/{clean_year}/items")

    async def update_year_item(self, section: str, year: str, item_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        clean_section = section.strip()
        clean_year = year.strip()
        clean_id = item_id.strip()
        if not clean_section:
            raise ValueError("section is required")
        if not clean_year:
            raise ValueError("year is required")
        if not clean_id:
            raise ValueError("item_id is required")

        if not isinstance(updates, dict) or not updates:
            raise ValueError("updates must be a non-empty object")

        if _contains_publish_intent(updates):
            raise ValueError("publish-like payloads are not allowed in this MCP server")

        return await self._request("PUT", f"/years/{clean_section}/{clean_year}/items/{clean_id}", json=updates)

    async def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        url = f"{self.api_base_url}{path}"
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(method, url, **kwargs)

        content_type = response.headers.get("content-type", "")
        parsed: Any
        if "application/json" in content_type:
            parsed = response.json()
        else:
            parsed = response.text

        if not response.is_success:
            message = "API request failed"
            if isinstance(parsed, dict) and parsed.get("error"):
                message = str(parsed["error"])
            raise ApiError(message=message, status_code=response.status_code, payload=parsed)

        return parsed


def _api_client() -> AdminApiClient:
    return AdminApiClient(_api_base_url)


def _wrap_api_call_result(result: Any) -> dict[str, Any]:
    return {
        "ok": True,
        "api_base_url": _api_base_url,
        "result": result,
    }


def _wrap_api_call_error(exc: Exception) -> dict[str, Any]:
    if isinstance(exc, ValueError):
        return {
            "ok": False,
            "api_base_url": _api_base_url,
            "error": {
                "message": str(exc),
                "status_code": 400,
            },
        }
    elif isinstance(exc, ApiError):
        return {
            "ok": False,
            "api_base_url": _api_base_url,
            "error": {
                "message": exc.message,
                "status_code": exc.status_code,
                "payload": exc.payload,
            },
        }
    else:  # pragma: no cover - defensive fallback
        return {
            "ok": False,
            "api_base_url": _api_base_url,
            "error": {
                "message": f"Unexpected error: {exc}",
                "status_code": 500,
            },
        }


async def _create_section_draft(section: str, draft: dict[str, Any]) -> dict[str, Any]:
    try:
        result = await _api_client().create_draft(section=section, draft=draft)
        return _wrap_api_call_result(result)
    except Exception as exc:
        return _wrap_api_call_error(exc)


@mcp.tool()
async def create_blog_post_draft(
    title: str,
    content: str,
    excerpt: str | None = None,
    tags: list[str] | None = None,
    cover_image_url: str | None = None,
    slug_hint: str | None = None,
) -> dict[str, Any]:
    """Create a blog post draft in section 'blog-posts'. Use for long-form posts with title, markdown body, tags, and optional cover image."""
    payload: dict[str, Any] = {
        "title": title,
        "content": content,
    }
    if excerpt:
        payload["excerpt"] = excerpt
    if tags:
        payload["tags"] = tags
    if cover_image_url:
        payload["coverImageUrl"] = cover_image_url
    if slug_hint:
        payload["slugHint"] = slug_hint
    return await _create_section_draft("blog-posts", payload)


@mcp.tool()
async def create_projects_draft(
    name: str,
    short_description: str,
    details: str,
    tech_stack: list[str] | None = None,
    repo_url: str | None = None,
    live_url: str | None = None,
) -> dict[str, Any]:
    """Create a projects draft in section 'projects'. Use for portfolio projects with stack, links, and detailed write-up."""
    payload: dict[str, Any] = {
        "name": name,
        "shortDescription": short_description,
        "details": details,
    }
    if tech_stack:
        payload["techStack"] = tech_stack
    if repo_url:
        payload["repoUrl"] = repo_url
    if live_url:
        payload["liveUrl"] = live_url
    return await _create_section_draft("projects", payload)


@mcp.tool()
async def create_experience_draft(
    company: str,
    role: str,
    start_date: str,
    end_date: str | None = None,
    location: str | None = None,
    highlights: list[str] | None = None,
) -> dict[str, Any]:
    """Create an experience draft in section 'experience'. Use for work experience entries with timeline and achievement bullets."""
    payload: dict[str, Any] = {
        "company": company,
        "role": role,
        "startDate": start_date,
    }
    if end_date:
        payload["endDate"] = end_date
    if location:
        payload["location"] = location
    if highlights:
        payload["highlights"] = highlights
    return await _create_section_draft("experience", payload)


@mcp.tool()
async def create_education_draft(
    institution: str,
    degree: str,
    field_of_study: str,
    start_year: int,
    end_year: int | None = None,
    notes: str | None = None,
) -> dict[str, Any]:
    """Create an education draft in section 'education'. Use for academic background with degree and study timeline."""
    payload: dict[str, Any] = {
        "institution": institution,
        "degree": degree,
        "fieldOfStudy": field_of_study,
        "startYear": start_year,
    }
    if end_year is not None:
        payload["endYear"] = end_year
    if notes:
        payload["notes"] = notes
    return await _create_section_draft("education", payload)


@mcp.tool()
async def create_certifications_draft(
    name: str,
    issuer: str,
    issue_date: str,
    credential_id: str | None = None,
    credential_url: str | None = None,
) -> dict[str, Any]:
    """Create a certifications draft in section 'certifications'. Use for certificates with issuer, date, and credential metadata."""
    payload: dict[str, Any] = {
        "name": name,
        "issuer": issuer,
        "issueDate": issue_date,
    }
    if credential_id:
        payload["credentialId"] = credential_id
    if credential_url:
        payload["credentialUrl"] = credential_url
    return await _create_section_draft("certifications", payload)


@mcp.tool()
async def create_achievements_draft(
    title: str,
    description: str,
    date: str | None = None,
    source: str | None = None,
) -> dict[str, Any]:
    """Create an achievements draft in section 'achievements'. Use for awards, recognitions, and notable milestones."""
    payload: dict[str, Any] = {
        "title": title,
        "description": description,
    }
    if date:
        payload["date"] = date
    if source:
        payload["source"] = source
    return await _create_section_draft("achievements", payload)


@mcp.tool()
async def list_drafts(section: str) -> dict[str, Any]:
    """List all drafts for a given section (e.g., 'blog-posts', 'projects', 'certifications'). Returns drafts ordered by _updatedAt descending."""
    try:
        result = await _api_client().list_drafts(section=section)
        return _wrap_api_call_result(result)
    except Exception as exc:
        return _wrap_api_call_error(exc)


@mcp.tool()
async def update_draft(section: str, draft_id: str, updates: dict[str, Any]) -> dict[str, Any]:
    """Update an existing draft in a given section. Pass only the fields you want to change. _updatedAt is automatically set."""
    try:
        result = await _api_client().update_draft(section=section, draft_id=draft_id, updates=updates)
        return _wrap_api_call_result(result)
    except Exception as exc:
        return _wrap_api_call_error(exc)


@mcp.tool()
async def list_blog_posts() -> dict[str, Any]:
    """List all published blog posts ordered by date descending."""
    try:
        result = await _api_client().list_blog_posts()
        return _wrap_api_call_result(result)
    except Exception as exc:
        return _wrap_api_call_error(exc)


@mcp.tool()
async def update_blog_post(post_id: str, updates: dict[str, Any]) -> dict[str, Any]:
    """Update an existing published blog post. Pass only the fields you want to change (e.g., title, content, date)."""
    try:
        result = await _api_client().update_blog_post(post_id=post_id, updates=updates)
        return _wrap_api_call_result(result)
    except Exception as exc:
        return _wrap_api_call_error(exc)


@mcp.tool()
async def list_flat_items(section: str) -> dict[str, Any]:
    """List all items in a flat section (social-links, schools, events, certifications, projects). Returns items ordered by 'order' field ascending."""
    try:
        result = await _api_client().list_flat_items(section=section)
        return _wrap_api_call_result(result)
    except Exception as exc:
        return _wrap_api_call_error(exc)


@mcp.tool()
async def update_flat_item(section: str, item_id: str, updates: dict[str, Any]) -> dict[str, Any]:
    """Update an existing item in a flat section. Pass only the fields you want to change."""
    try:
        result = await _api_client().update_flat_item(section=section, item_id=item_id, updates=updates)
        return _wrap_api_call_result(result)
    except Exception as exc:
        return _wrap_api_call_error(exc)


@mcp.tool()
async def list_years(section: str) -> dict[str, Any]:
    """List all year documents in a year-grouped section (service-learning, achievements). Returns years ordered by 'order' field ascending."""
    try:
        result = await _api_client().list_years(section=section)
        return _wrap_api_call_result(result)
    except Exception as exc:
        return _wrap_api_call_error(exc)


@mcp.tool()
async def list_year_items(section: str, year: str) -> dict[str, Any]:
    """List all items for a specific year in a year-grouped section. Returns items ordered by 'order' field ascending."""
    try:
        result = await _api_client().list_year_items(section=section, year=year)
        return _wrap_api_call_result(result)
    except Exception as exc:
        return _wrap_api_call_error(exc)


@mcp.tool()
async def update_year_item(section: str, year: str, item_id: str, updates: dict[str, Any]) -> dict[str, Any]:
    """Update an existing item in a year-grouped section. Pass only the fields you want to change."""
    try:
        result = await _api_client().update_year_item(section=section, year=year, item_id=item_id, updates=updates)
        return _wrap_api_call_result(result)
    except Exception as exc:
        return _wrap_api_call_error(exc)


@mcp.tool()
def get_server_config() -> dict[str, Any]:
    """Return the active server configuration and capability summary."""
    return {
        "ok": True,
        "api_base_url": _api_base_url,
        "capabilities": {
            "drafts": [
                "list_drafts",
                "create_blog_post_draft",
                "create_projects_draft",
                "create_experience_draft",
                "create_education_draft",
                "create_certifications_draft",
                "create_achievements_draft",
                "update_draft",
            ],
            "blog_posts": [
                "list_blog_posts",
                "update_blog_post",
            ],
            "flat_sections": [
                "list_flat_items",
                "update_flat_item",
            ],
            "year_sections": [
                "list_years",
                "list_year_items",
                "update_year_item",
            ],
        },
        "supported_sections": {
            "flat": ["social-links", "schools", "events", "certifications", "projects"],
            "years": ["service-learning", "achievements"],
            "blog": ["blog-posts"],
        },
        "note": "Publishing and deletion capabilities are not available in this MCP server. All deletions must be performed via the admin UI.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="www-admin Drafts MCP Server (FastMCP)")
    parser.add_argument(
        "--api-base-url",
        default=None,
        help="Base API URL (e.g. http://localhost:3000 or http://localhost:3000/api)",
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default="stdio",
        help="MCP transport to run",
    )

    args = parser.parse_args()
    _configure_api_base_url(args.api_base_url)
    mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
