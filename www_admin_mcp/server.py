from __future__ import annotations

"""FastMCP server exposing the www-admin HTTP API as MCP tools."""

import os
from typing import Any

import httpx
from fastmcp import FastMCP

mcp = FastMCP("www-admin-api")


def get_base_url() -> str:
    """Return the base URL for the www-admin API."""
    return os.getenv("WWW_ADMIN_API_BASE_URL", "https://localhost:3000").rstrip("/")


def get_auth_token() -> str | None:
    """Return optional bearer token for upstream API authentication."""
    token = os.getenv("WWW_ADMIN_API_TOKEN", "").strip()
    return token or None


def get_verify_value() -> bool | str:
    """Return TLS verify setting: system trust store by default, or CA bundle path."""
    ca_bundle = os.getenv("WWW_ADMIN_CA_BUNDLE", "").strip()
    return ca_bundle or True


def is_drafts_only() -> bool:
    """Return True when non-draft API endpoints should be blocked."""
    value = os.getenv("WWW_ADMIN_DRAFTS_ONLY", "false").strip().lower()
    return value in {"1", "true", "yes", "on"}


def normalize_path(path: str) -> str:
    """Ensure the request path is absolute."""
    return path if path.startswith("/") else f"/{path}"


def ensure_endpoint_allowed(path: str) -> None:
    """Enforce drafts-only mode restrictions."""
    if is_drafts_only() and not path.startswith("/api/drafts/"):
        raise PermissionError(
            "This MCP server is running in drafts-only mode. Only /api/drafts/* endpoints are allowed."
        )


def api_request(
    method: str,
    path: str,
    payload: dict[str, Any] | None = None,
    params: dict[str, Any] | None = None,
) -> Any:
    """Execute an HTTP request to the admin API and return parsed response data.

    Args:
        method: HTTP method like "GET", "POST", "PUT", or "DELETE".
        path: API path starting with "/api/...".
        payload: Optional JSON body dictionary for POST/PUT requests.
        params: Optional query-string parameters.

    Returns:
        Parsed JSON response when content type is JSON, otherwise a dictionary with
        status/body fields.
    """
    clean_path = normalize_path(path)
    ensure_endpoint_allowed(clean_path)

    headers = {"Accept": "application/json"}
    token = get_auth_token()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = httpx.request(
        method=method.upper(),
        url=f"{get_base_url()}{clean_path}",
        headers=headers,
        json=payload,
        params=params,
        timeout=30.0,
        proxy="http://localhost:1055",
        verify=get_verify_value(),
    )
    response.raise_for_status()

    if not response.content:
        return {"status": response.status_code}

    content_type = response.headers.get("content-type", "").lower()
    if "application/json" in content_type:
        return response.json()
    return {"status": response.status_code, "body": response.text}


@mcp.tool()
def get_server_config() -> dict[str, Any]:
    """Return runtime config used by this MCP server instance.

    No arguments are required.
    """
    verify_value = get_verify_value()
    return {
        "base_url": get_base_url(),
        "drafts_only": is_drafts_only(),
        "verify": "system-trust-store" if verify_value is True else verify_value,
    }


@mcp.tool()
def list_drafts(section: str) -> Any:
    """List draft documents for one section.

    Args:
        section: Draft section key, usually one of:
            - "blog-posts"
            - "events"
            - "certifications"
            - "projects"
            - "achievements"
            - "service-learning"
    """
    return api_request("GET", f"/api/drafts/{section}")


@mcp.tool()
def create_draft(section: str, payload: dict[str, Any]) -> Any:
    """Create a draft document under drafts/{section}/items.

    Args:
        section: Draft section key (same values as list_drafts).
        payload: Draft JSON object. Payload keys should match the target section schema.
            Metadata keys:
            - _linkedItemId (string|null): optional. null for "new item" draft,
              or target item ID for "edit existing item" draft.

            Content keys by section:
            - blog-posts:
              - slug (string, required for publish)
              - title (string, required for publish)
              - date (string, required for publish)
              - excerpt (string, required for publish)
              - content (string markdown, required for publish)
              - tags (list[string], optional)
              - readTime (number, optional)
            - events / certifications:
              - slug (string, optional)
              - name (string)
              - role (string)
              - description (string)
              - long_description (string markdown)
              - image (string URL/path, optional)
              - image_alt (string, optional)
              - order (number)
            - projects:
              - slug (string, optional)
              - name (string)
              - role (string)
              - description (string)
              - long_description (string markdown)
              - image (string URL/path, optional)
              - image_alt (string, optional)
              - github (string URL, optional)
              - play_store (string URL, optional)
              - app_store (string URL, optional)
              - google_drive (string URL, optional)
              - order (number)
            - achievements / service-learning:
              - year (integer)
              - slug (string, optional)
              - name (string)
              - role (string)
              - description (string)
              - long_description (string markdown)
              - image (string URL/path, optional)
              - image_alt (string, optional)
              - order (number)
    """
    return api_request("POST", f"/api/drafts/{section}", payload=payload)


@mcp.tool()
def update_draft(section: str, draft_id: str, payload: dict[str, Any]) -> Any:
    """Update a draft document by ID.

    Args:
        section: Draft section key.
        draft_id: Draft document ID from list_drafts/create_draft.
        payload: Partial or full draft fields to merge into the draft.
            Accepts the same keys documented in create_draft payload.
            Common keys used by agents:
            - _linkedItemId (string|null)
            - slug, title, date, excerpt, content, tags, readTime
            - name, role, description, long_description, image, image_alt, order
            - year (for achievements/service-learning)
            - github, play_store, app_store, google_drive (projects)
    """
    return api_request("PUT", f"/api/drafts/{section}/{draft_id}", payload=payload)


@mcp.tool()
def delete_draft(section: str, draft_id: str) -> Any:
    """Delete a draft document by ID.

    Args:
        section: Draft section key.
        draft_id: Draft document ID.
    """
    return api_request("DELETE", f"/api/drafts/{section}/{draft_id}")


@mcp.tool()
def list_blog_posts() -> Any:
    """List blog post documents.

    No arguments are required.
    """
    return api_request("GET", "/api/blog-posts")


@mcp.tool()
def create_blog_post(payload: dict[str, Any]) -> Any:
    """Create a blog post document.

    Args:
        payload: Blog post object.
            Required keys:
            - slug (string): unique ID, e.g. "my-post-title"
            - title (string)
            - date (string): usually "YYYY-MM-DD"
            - excerpt (string)
            - content (string markdown)
            Optional keys:
            - tags (list[string])
            - readTime (number, minutes)
    """
    return api_request("POST", "/api/blog-posts", payload=payload)


@mcp.tool()
def update_blog_post(post_id: str, payload: dict[str, Any]) -> Any:
    """Update a blog post document by ID.

    Args:
        post_id: Blog post ID (slug).
        payload: Partial or full blog post fields to merge.
            Allowed keys:
            - slug (string)
            - title (string)
            - date (string, YYYY-MM-DD)
            - excerpt (string)
            - content (string markdown)
            - tags (list[string])
            - readTime (number)
    """
    return api_request("PUT", f"/api/blog-posts/{post_id}", payload=payload)


@mcp.tool()
def delete_blog_post(post_id: str) -> Any:
    """Delete a blog post document by ID.

    Args:
        post_id: Blog post ID (slug).
    """
    return api_request("DELETE", f"/api/blog-posts/{post_id}")


@mcp.tool()
def list_flat_items(section: str) -> Any:
    """List items for a flat section.

    Args:
        section: One of:
            - "social-links"
            - "schools"
            - "events"
            - "certifications"
            - "projects"
    """
    return api_request("GET", f"/api/flat/{section}")


@mcp.tool()
def create_flat_item(section: str, payload: dict[str, Any]) -> Any:
    """Create an item in a flat section.

    Args:
        section: Flat section key (same values as list_flat_items).
        payload: JSON object for that section.
            section="social-links":
            - name (string, required)
            - url (string, required)
            - order (number, required)

            section="schools":
            - school (string, required)
            - logo (string URL/path, optional)
            - logo_alt (string, optional)
            - roles (list[string], required)
            - order (number, required)

            section="events" or "certifications":
            - slug (string, optional)
            - name (string, required)
            - role (string, required)
            - description (string, required)
            - long_description (string markdown, required)
            - image (string URL/path, optional)
            - image_alt (string, optional)
            - order (number, required)

            section="projects":
            - slug (string, optional)
            - name (string, required)
            - role (string, required)
            - description (string, required)
            - long_description (string markdown, required)
            - image (string URL/path, optional)
            - image_alt (string, optional)
            - github (string URL, optional)
            - play_store (string URL, optional)
            - app_store (string URL, optional)
            - google_drive (string URL, optional)
            - order (number, required)
    """
    return api_request("POST", f"/api/flat/{section}", payload=payload)


@mcp.tool()
def update_flat_item(section: str, item_id: str, payload: dict[str, Any]) -> Any:
    """Update an item in a flat section by ID.

    Args:
        section: Flat section key.
        item_id: Item document ID.
        payload: Partial or full section fields to merge.
            Allowed keys are the same as create_flat_item for the selected section.
    """
    return api_request("PUT", f"/api/flat/{section}/{item_id}", payload=payload)


@mcp.tool()
def delete_flat_item(section: str, item_id: str) -> Any:
    """Delete an item in a flat section by ID.

    Args:
        section: Flat section key.
        item_id: Item document ID.
    """
    return api_request("DELETE", f"/api/flat/{section}/{item_id}")


@mcp.tool()
def list_year_items(section: str) -> Any:
    """List items from the unified year-based API for a section.

    Args:
        section: One of:
            - "achievements"
            - "service-learning"
    """
    return api_request("GET", f"/api/years/{section}/items")


@mcp.tool()
def create_year_item(section: str, payload: dict[str, Any]) -> Any:
    """Create an item in the unified year-based API.

    Args:
        section: "achievements" or "service-learning".
        payload: JSON object.
            Required keys:
            - year (integer)
            - name (string)
            - role (string)
            - description (string)
            - order (number)
            Optional keys:
            - slug (string)
            - long_description (string markdown)
            - image (string URL/path)
            - image_alt (string)
            Notes:
            - For achievements, long_description is optional.
            - For service-learning, long_description is usually required by UI workflows.
    """
    return api_request("POST", f"/api/years/{section}/items", payload=payload)


@mcp.tool()
def update_year_item(section: str, item_id: str, payload: dict[str, Any]) -> Any:
    """Update a unified year-based item by ID.

    Args:
        section: "achievements" or "service-learning".
        item_id: Composite ID in the form "{yearId}:{itemId}".
        payload: Partial or full fields to merge.
            Allowed keys:
            - year (integer): required only when moving item between years
            - slug (string)
            - name (string)
            - role (string)
            - description (string)
            - long_description (string markdown)
            - image (string URL/path)
            - image_alt (string)
            - order (number)
    """
    return api_request("PUT", f"/api/years/{section}/items/{item_id}", payload=payload)


@mcp.tool()
def delete_year_item(section: str, item_id: str) -> Any:
    """Delete a unified year-based item by ID.

    Args:
        section: "achievements" or "service-learning".
        item_id: Composite ID in the form "{yearId}:{itemId}".
    """
    return api_request("DELETE", f"/api/years/{section}/items/{item_id}")


def main() -> None:
    """Start the MCP server using FastMCP defaults."""
    mcp.run()


if __name__ == "__main__":
    main()
