# www-admin MCP Server (Python + FastMCP)

This project provides a Python FastMCP server that implements read, create, and update operations for the `www-admin` API across all sections.

The server does not expose publishing or deletion capabilities and rejects publish-like payloads.

## What this MCP server allows

### Draft Operations
- **Create** section-specific drafts with dedicated tools:
  - `create_blog_post_draft`
  - `create_projects_draft`
  - `create_experience_draft`
  - `create_education_draft`
  - `create_certifications_draft`
  - `create_achievements_draft`
- **List** all drafts in a section: `list_drafts(section)`
- **Update** existing drafts: `update_draft(section, draft_id, updates)`

### Blog Posts
- **List** all published blog posts: `list_blog_posts()`
- **Update** existing blog posts: `update_blog_post(post_id, updates)`

### Flat Sections
Works with: `social-links`, `schools`, `events`, `certifications`, `projects`
- **List** all items: `list_flat_items(section)`
- **Update** items: `update_flat_item(section, item_id, updates)`

### Year-Grouped Sections
Works with: `service-learning`, `achievements`
- **List** years: `list_years(section)`
- **List** items in a year: `list_year_items(section, year)`
- **Update** year items: `update_year_item(section, year, item_id, updates)`

### Configuration
- Read active config: `get_server_config()`

## What this MCP server blocks

- No direct publishing capabilities (must use admin UI)
- No deletion capabilities (must use admin UI)
- No direct creation of published items (create drafts instead)
- No year/flat document creation (structure managed via admin UI)
- Payloads containing publish intent (e.g., `published: true` or `status: "published"`) are rejected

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

### Draft Operations
- `create_blog_post_draft(title, content, excerpt?, tags?, cover_image_url?, slug_hint?)`
- `create_projects_draft(name, short_description, details, tech_stack?, repo_url?, live_url?)`
- `create_experience_draft(company, role, start_date, end_date?, location?, highlights?)`
- `create_education_draft(institution, degree, field_of_study, start_year, end_year?, notes?)`
- `create_certifications_draft(name, issuer, issue_date, credential_id?, credential_url?)`
- `create_achievements_draft(title, description, date?, source?)`
- `list_drafts(section)` - List all drafts in a section
- `update_draft(section, draft_id, updates)` - Update an existing draft

### Blog Posts
- `list_blog_posts()` - List all published blog posts
- `update_blog_post(post_id, updates)` - Update a published blog post

### Flat Sections
- `list_flat_items(section)` - List items in flat sections (social-links, schools, events, certifications, projects)
- `update_flat_item(section, item_id, updates)` - Update a flat section item

### Year-Grouped Sections
- `list_years(section)` - List years in year-grouped sections (service-learning, achievements)
- `list_year_items(section, year)` - List items for a specific year
- `update_year_item(section, year, item_id, updates)` - Update a year item

### Configuration
- `get_server_config()` - Get server configuration and capabilities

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
