# Quick Reference for AI Assistants

This is a quick reference guide for AI assistants using the www-admin MCP Server.

## Tool Categories

### 📝 Draft Management (6 create tools + 2 operations)

**Create Drafts:**
- `create_blog_post_draft(title, content, excerpt?, tags?, cover_image_url?, slug_hint?)`
- `create_projects_draft(name, short_description, details, tech_stack?, repo_url?, live_url?)`
- `create_experience_draft(company, role, start_date, end_date?, location?, highlights?)`
- `create_education_draft(institution, degree, field_of_study, start_year, end_year?, notes?)`
- `create_certifications_draft(name, issuer, issue_date, credential_id?, credential_url?)`
- `create_achievements_draft(title, description, date?, source?)`

**Manage Drafts:**
- `list_drafts(section)` → List all drafts
- `update_draft(section, draft_id, updates)` → Update draft

### 📰 Blog Posts (2 tools)
- `list_blog_posts()` → List all blog posts
- `update_blog_post(post_id, updates)` → Update blog post

### 📦 Flat Sections (2 tools)
Sections: `social-links`, `schools`, `events`, `certifications`, `projects`

- `list_flat_items(section)` → List items
- `update_flat_item(section, item_id, updates)` → Update item

### 📅 Year-Grouped Sections (3 tools)
Sections: `service-learning`, `achievements`

- `list_years(section)` → List all years
- `list_year_items(section, year)` → List items in year
- `update_year_item(section, year, item_id, updates)` → Update item

### ⚙️ Configuration (1 tool)
- `get_server_config()` → Get capabilities and supported sections

## Total: 16 Tools

## Quick Decision Tree

```
Do you need to...

CREATE new content?
├─ Is it a new draft?
│  └─ Use appropriate create_*_draft() tool
│
VIEW/LIST content?
├─ Drafts? → list_drafts(section)
├─ Blog posts? → list_blog_posts()
├─ Flat section? → list_flat_items(section)
├─ Year section?
│  ├─ Years? → list_years(section)
│  └─ Items? → list_year_items(section, year)
│
UPDATE content?
├─ Draft? → update_draft(section, draft_id, updates)
├─ Blog post? → update_blog_post(post_id, updates)
├─ Flat section? → update_flat_item(section, item_id, updates)
└─ Year section? → update_year_item(section, year, item_id, updates)
│
DELETE content?
└─ ⛔ NOT ALLOWED - Must use admin UI
```

## Section Quick Reference

| Section | Type | Tools Available |
|---------|------|----------------|
| `blog-posts` | Blog | list_blog_posts, update_blog_post, list_drafts, update_draft |
| `projects` | Flat | list_flat_items, update_flat_item, list_drafts, update_draft |
| `events` | Flat | list_flat_items, update_flat_item, list_drafts, update_draft |
| `certifications` | Flat | list_flat_items, update_flat_item, list_drafts, update_draft |
| `schools` | Flat | list_flat_items, update_flat_item, list_drafts, update_draft |
| `social-links` | Flat | list_flat_items, update_flat_item, list_drafts, update_draft |
| `service-learning` | Years | list_years, list_year_items, update_year_item, list_drafts, update_draft |
| `achievements` | Years | list_years, list_year_items, update_year_item, list_drafts, update_draft |
| `experience` | Draft-only | list_drafts, update_draft |
| `education` | Draft-only | list_drafts, update_draft |

## Common Workflows

### Create and Publish a Blog Post
```
1. create_blog_post_draft(...) → Get draft_id
2. [User reviews in admin UI]
3. [User publishes via admin UI]
4. list_blog_posts() → Verify it's published
```

### Edit an Existing Blog Post
```
1. list_blog_posts() → Get post_id
2. update_blog_post(post_id, updates)
```

### Create a Project Entry
```
1. create_projects_draft(...) → Get draft_id
2. [User reviews in admin UI]
3. [User publishes via admin UI]
4. list_flat_items("projects") → Verify it's published
```

### Update an Achievement
```
1. list_years("achievements") → Get available years
2. list_year_items("achievements", "2024") → Get item_id
3. update_year_item("achievements", "2024", item_id, updates)
```

### Clean Up Old Drafts
```
1. list_drafts("blog-posts") → Get all drafts
2. Review drafts
3. delete_draft("blog-posts", draft_id) for each unwanted draft
```

## Important Notes

- ✅ All read operations are safe and non-destructive
- ⚠️ Update operations modify existing content
- 🚫 Delete operations are permanent
- 🔒 Publishing is intentionally blocked (must use admin UI)
- 📝 Drafts are auto-saved with timestamps (_createdAt, _updatedAt)
- 🔗 Drafts can link to published items via _linkedItemId

## Error Prevention

- Always list items first to get correct IDs
- Use partial updates (only include changed fields)
- Check response `ok` field before proceeding
- Don't include publish-related fields in updates
- Verify section names against supported_sections

## 💡 Pro Tips

1. **Always List First**: Use list tools to get correct IDs before updates
2. **Partial Updates**: Only include fields you want to change
3. **Draft Workflow**: Use drafts for review before publishing
4. **Check Responses**: Always verify `ok: true` in responses
5. **Link Drafts**: Use `_linkedItemId` when editing published content
6. **Delete via Admin UI**: For safety, all deletions must be done through the admin UI

## Important Notes

- ✅ All read operations are safe and non-destructive
- ⚠️ Update operations modify existing content
- 🚫 Delete operations NOT ALLOWED (must use admin UI)
- 🔒 Publishing is intentionally blocked (must use admin UI)
- 📝 Drafts are auto-saved with timestamps (_createdAt, _updatedAt)
- 🔗 Drafts can link to published items via _linkedItemId

## Error Prevention

- Always list items first to get correct IDs
- Use partial updates (only include changed fields)
- Check response `ok` field before proceeding
- Don't include publish-related fields in updates
- Verify section names against supported_sections

## Response Format
All tools return: `{ok: bool, api_base_url: str, result?: any, error?: object}`
