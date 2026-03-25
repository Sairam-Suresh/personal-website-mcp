# www-admin Drafts MCP Server (Python + FastMCP)

This project provides a Python FastMCP server that implements only draft creation for the `www-admin` API.

Scope is intentionally restricted to:
- `POST /api/drafts/:section`
- Blog post drafts are written to section `blog-posts`.

The server does not expose publishing capabilities and rejects publish-like payloads.

## What this MCP server allows

- Create section-specific drafts with dedicated tools:
  - `create_blog_post_draft`
  - `create_projects_draft`
  - `create_experience_draft`
  - `create_education_draft`
  - `create_certifications_draft`
  - `create_achievements_draft`
- Read active config and restrictions (`get_server_config` tool)

## What this MCP server blocks

- No blog publish endpoints
- No blog update/delete endpoints
- No years/flat creation endpoints
- Payloads containing publish intent (for example `published: true` or `status: "published"`) are rejected

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Or install as a package:

```bash
pip install -e .
```

Install directly from Git:

```bash
pip install "git+https://github.com/<your-org>/<your-repo>.git"
```

Install from a specific branch/tag/commit:

```bash
pip install "git+https://github.com/<your-org>/<your-repo>.git@main"
```

Python requirement: 3.10+

## Run

Stdio transport (common MCP usage):

```bash
python -m www_admin_mcp.server --api-base-url http://localhost:3000 --transport stdio
```

If installed as a script:

```bash
www-admin-mcp --api-base-url http://localhost:3000 --transport stdio
```

Equivalent module invocation (works immediately after pip install):

```bash
python -m www_admin_mcp --api-base-url http://localhost:3000 --transport stdio
```

## API base URL behavior

- `--api-base-url https://admin.example.com` becomes `https://admin.example.com/api`
- `--api-base-url https://admin.example.com/api` is used as-is

Priority order:
1. CLI option `--api-base-url`
2. Environment variable `WWW_ADMIN_API_URL`
3. Default `http://localhost:3000/api`

## MCP tools

- `create_blog_post_draft(title, content, excerpt?, tags?, cover_image_url?, slug_hint?)`
- `create_projects_draft(name, short_description, details, tech_stack?, repo_url?, live_url?)`
- `create_experience_draft(company, role, start_date, end_date?, location?, highlights?)`
- `create_education_draft(institution, degree, field_of_study, start_year, end_year?, notes?)`
- `create_certifications_draft(name, issuer, issue_date, credential_id?, credential_url?)`
- `create_achievements_draft(title, description, date?, source?)`
- `get_server_config()`

Success response shape:

```json
{
  "ok": true,
  "api_base_url": "http://localhost:3000/api",
  "result": {
    "id": "new-draft-id"
  }
}
```

Error response shape:

```json
{
  "ok": false,
  "api_base_url": "http://localhost:3000/api",
  "error": {
    "message": "publish-like payloads are not allowed in this MCP server",
    "status_code": 400
  }
}
```
