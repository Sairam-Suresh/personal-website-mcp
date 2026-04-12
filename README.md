# www-admin MCP server

Simple FastMCP server for the existing `www-admin` HTTP API surface.

## Install

```bash
pip3 install ./mcp
```

## Run

```bash
www-admin-mcp
```

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `WWW_ADMIN_API_BASE_URL` | `https://localhost:3000` | Base URL for the admin API |
| `WWW_ADMIN_API_TOKEN` | *(unset)* | Optional bearer token |
| `WWW_ADMIN_DRAFTS_ONLY` | `false` | If true, only `/api/drafts/*` tools are allowed |
| `WWW_ADMIN_CA_BUNDLE` | *(unset)* | Optional `.crt`/CA bundle path for TLS verification |

TLS behavior:

- By default, it uses the **system trust store**.
- If `WWW_ADMIN_CA_BUNDLE` is set, that certificate bundle is used instead.

## Exposed tools

- Drafts: `list_drafts`, `create_draft`, `update_draft`, `delete_draft`
- Blog posts: `list_blog_posts`, `create_blog_post`, `update_blog_post`, `delete_blog_post`
- Flat sections: `list_flat_items`, `create_flat_item`, `update_flat_item`, `delete_flat_item`
- Year-unified sections: `list_year_items`, `create_year_item`, `update_year_item`, `delete_year_item`
- Config: `get_server_config`
