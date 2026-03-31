# Usage Guide

This guide explains how to use the www-admin MCP Server to interact with your personal website's admin panel.

## Overview

The MCP server provides tools to:
- **Manage Drafts**: Create, list, update, and delete drafts across all sections
- **Manage Blog Posts**: List, update, and delete published blog posts
- **Manage Flat Sections**: List, update, and delete items in flat sections (projects, events, certifications, schools, social links)
- **Manage Year-Grouped Sections**: List, update, and delete items in year-grouped sections (achievements, service-learning)

## Section Types

### Flat Sections
Single-level collections with items ordered by the `order` field:
- `social-links` - Social media links
- `schools` - Educational institutions
- `events` - Events and conferences
- `certifications` - Certificates and qualifications
- `projects` - Portfolio projects

### Year-Grouped Sections
Nested collections organized by year:
- `service-learning` - Service learning activities by year
- `achievements` - Achievements and awards by year

### Blog Posts
Special section for blog content:
- `blog-posts` - Published blog posts

## Common Operations

### Working with Drafts

#### Create a Draft
```python
# Create a blog post draft
create_blog_post_draft(
    title="My New Post",
    content="# Introduction\n\nPost content here...",
    excerpt="A short description",
    tags=["tech", "tutorial"],
    cover_image_url="https://example.com/image.jpg",
    slug_hint="my-new-post"
)

# Create a project draft
create_projects_draft(
    name="Awesome Project",
    short_description="A brief description",
    details="# Project Details\n\nDetailed information...",
    tech_stack=["Python", "FastAPI", "PostgreSQL"],
    repo_url="https://github.com/user/repo",
    live_url="https://example.com"
)
```

#### List Drafts
```python
# List all blog post drafts
list_drafts(section="blog-posts")

# List all project drafts
list_drafts(section="projects")
```

#### Update a Draft
```python
# Update a draft (only include fields you want to change)
update_draft(
    section="blog-posts",
    draft_id="draft123",
    updates={
        "title": "Updated Title",
        "content": "Updated content..."
    }
)
```

#### Delete a Draft
```python
# Delete a draft
delete_draft(section="blog-posts", draft_id="draft123")
```

### Working with Blog Posts

#### List All Blog Posts
```python
list_blog_posts()
```

#### Update a Blog Post
```python
update_blog_post(
    post_id="my-post-slug",
    updates={
        "title": "Updated Title",
        "content": "Updated content...",
        "date": "2024-01-15"
    }
)
```

#### Delete a Blog Post
```python
delete_blog_post(post_id="my-post-slug")
```

### Working with Flat Sections

#### List Items
```python
# List all projects
list_flat_items(section="projects")

# List all certifications
list_flat_items(section="certifications")

# List all events
list_flat_items(section="events")
```

#### Update an Item
```python
update_flat_item(
    section="projects",
    item_id="abc123",
    updates={
        "name": "Updated Project Name",
        "description": "Updated description"
    }
)
```

#### Delete an Item
```python
delete_flat_item(section="projects", item_id="abc123")
```

### Working with Year-Grouped Sections

#### List Years
```python
# List all years in service-learning section
list_years(section="service-learning")

# List all years in achievements section
list_years(section="achievements")
```

#### List Items in a Year
```python
# List all service-learning items for 2024
list_year_items(section="service-learning", year="2024")

# List all achievements for 2023
list_year_items(section="achievements", year="2023")
```

#### Update a Year Item
```python
update_year_item(
    section="service-learning",
    year="2024",
    item_id="item123",
    updates={
        "name": "Updated Activity",
        "description": "Updated description"
    }
)
```

#### Delete a Year Item
```python
delete_year_item(
    section="achievements",
    year="2024",
    item_id="item123"
)
```

## Response Format

All tools return a consistent response format:

### Success Response
```json
{
  "ok": true,
  "api_base_url": "https://admin.sairamsuresh.is-a.dev/api",
  "result": {
    "id": "new-draft-id"
  }
}
```

### Error Response
```json
{
  "ok": false,
  "api_base_url": "https://admin.sairamsuresh.is-a.dev/api",
  "error": {
    "message": "Error description",
    "status_code": 400
  }
}
```

## Security Features

The MCP server includes built-in security measures:

### Publish Protection
The server automatically rejects any payloads that attempt to publish content directly. The following patterns are blocked:
- Keys: `publish`, `published`, `ispublished`, `is_published`, `visibility`, `status`, `state`, `live`
- Values: `publish`, `published`, `public`, `live`, `production`

This ensures that all publishing must be done through the admin UI, maintaining proper workflow control.

### Examples of Blocked Payloads
```python
# ❌ This will be rejected
update_draft(
    section="blog-posts",
    draft_id="draft123",
    updates={
        "title": "My Post",
        "published": True  # BLOCKED
    }
)

# ❌ This will be rejected
update_blog_post(
    post_id="post123",
    updates={
        "status": "published"  # BLOCKED
    }
)

# ✅ This is allowed
update_draft(
    section="blog-posts",
    draft_id="draft123",
    updates={
        "title": "My Post",
        "content": "Updated content"
    }
)
```

## Best Practices

1. **Use Drafts for New Content**: Always create drafts first, review them in the admin UI, then publish through the UI.

2. **Partial Updates**: When updating, only include the fields you want to change. Other fields will remain unchanged.

3. **Check Responses**: Always check the `ok` field in responses to ensure operations succeeded.

4. **Link Drafts to Published Items**: When editing published content, include `_linkedItemId` in the draft to link it to the original item.

5. **List Before Delete**: Always list items to get the correct IDs before attempting to delete.

## Getting Server Configuration

To see all available capabilities and supported sections:

```python
get_server_config()
```

This returns:
```json
{
  "ok": true,
  "api_base_url": "https://admin.sairamsuresh.is-a.dev/api",
  "capabilities": {
    "drafts": [...],
    "blog_posts": [...],
    "flat_sections": [...],
    "year_sections": [...]
  },
  "supported_sections": {
    "flat": ["social-links", "schools", "events", "certifications", "projects"],
    "years": ["service-learning", "achievements"],
    "blog": ["blog-posts"]
  },
  "note": "Publishing capabilities are not available in this MCP server."
}
```

## Troubleshooting

### "section is required" Error
Make sure you're passing a valid section name. Check `get_server_config()` for supported sections.

### "draft_id is required" Error
Ensure you're providing the correct draft ID. Use `list_drafts(section)` to find the ID.

### "publish-like payloads are not allowed" Error
Remove any fields that might indicate publishing intent (see Security Features section).

### API Connection Issues
Verify your API base URL is correct:
- Check the `--api-base-url` CLI argument
- Or set the `WWW_ADMIN_API_URL` environment variable
- Or use the default: `https://admin.sairamsuresh.is-a.dev/api`
