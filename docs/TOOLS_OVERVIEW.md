# MCP Tools Overview

## 🛠️ Complete Tool List (20 Tools)

```
www-admin MCP Server
│
├── 📝 Draft Creation (6 tools)
│   ├── create_blog_post_draft
│   ├── create_projects_draft
│   ├── create_experience_draft
│   ├── create_education_draft
│   ├── create_certifications_draft
│   └── create_achievements_draft
│
├── 📋 Draft Management (3 tools)
│   ├── list_drafts
│   ├── update_draft
│   └── delete_draft
│
├── 📰 Blog Posts (3 tools)
│   ├── list_blog_posts
│   ├── update_blog_post
│   └── delete_blog_post
│
├── 📦 Flat Sections (3 tools)
│   ├── list_flat_items
│   ├── update_flat_item
│   └── delete_flat_item
│
├── 📅 Year-Grouped Sections (4 tools)
│   ├── list_years
│   ├── list_year_items
│   ├── update_year_item
│   └── delete_year_item
│
└── ⚙️ Configuration (1 tool)
    └── get_server_config
```

## 🗂️ Section Coverage Matrix

| Section | Type | Create Draft | List | Update | Delete | List Drafts | Update Draft | Delete Draft |
|---------|------|--------------|------|--------|--------|-------------|--------------|--------------|
| **blog-posts** | Blog | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **projects** | Flat | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **events** | Flat | - | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **certifications** | Flat | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **schools** | Flat | - | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **social-links** | Flat | - | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **service-learning** | Years | - | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **achievements** | Years | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **experience** | Draft-only | ✅ | - | - | - | ✅ | ✅ | ✅ |
| **education** | Draft-only | ✅ | - | - | - | ✅ | ✅ | ✅ |

**Legend:**
- ✅ = Supported
- `-` = Not applicable (no dedicated create tool, but can create via generic drafts)

## 🔄 Operation Flow Diagrams

### Creating New Content
```
1. Create Draft
   └─> create_*_draft() → returns draft_id
       └─> AI can list_drafts() to verify
           └─> [User reviews in admin UI]
               └─> [User publishes via admin UI]
                   └─> AI can list_*_items() to verify publication
```

### Editing Existing Content
```
1. Direct Edit (Published Items)
   └─> list_*_items() → get item_id
       └─> update_*_item(item_id, updates) → immediate update

2. Edit via Draft (Safer)
   └─> list_*_items() → get item_id
       └─> create_*_draft(_linkedItemId=item_id) → draft_id
           └─> update_draft(draft_id, updates)
               └─> [User reviews in admin UI]
                   └─> [User publishes via admin UI]
```

### Cleaning Up
```
1. Delete Published Item
   └─> list_*_items() → get item_id
       └─> delete_*_item(item_id) → permanent deletion

2. Delete Draft
   └─> list_drafts(section) → get draft_id
       └─> delete_draft(section, draft_id) → draft removed
```

## 📊 API Endpoint Mapping

### Drafts
| Tool | Method | Endpoint |
|------|--------|----------|
| `create_*_draft` | POST | `/api/drafts/{section}` |
| `list_drafts` | GET | `/api/drafts/{section}` |
| `update_draft` | PUT | `/api/drafts/{section}/{id}` |
| `delete_draft` | DELETE | `/api/drafts/{section}/{id}` |

### Blog Posts
| Tool | Method | Endpoint |
|------|--------|----------|
| `list_blog_posts` | GET | `/api/blog-posts` |
| `update_blog_post` | PUT | `/api/blog-posts/{id}` |
| `delete_blog_post` | DELETE | `/api/blog-posts/{id}` |

### Flat Sections
| Tool | Method | Endpoint |
|------|--------|----------|
| `list_flat_items` | GET | `/api/flat/{section}` |
| `update_flat_item` | PUT | `/api/flat/{section}/{id}` |
| `delete_flat_item` | DELETE | `/api/flat/{section}/{id}` |

### Year-Grouped Sections
| Tool | Method | Endpoint |
|------|--------|----------|
| `list_years` | GET | `/api/years/{section}` |
| `list_year_items` | GET | `/api/years/{section}/{year}/items` |
| `update_year_item` | PUT | `/api/years/{section}/{year}/items/{id}` |
| `delete_year_item` | DELETE | `/api/years/{section}/{year}/items/{id}` |

## 🎯 Common Use Cases

### Use Case 1: Create a New Blog Post
```python
# Step 1: Create draft
create_blog_post_draft(
    title="My New Post",
    content="# Introduction\n\nContent here...",
    tags=["tech", "tutorial"]
)

# Step 2: List drafts to verify
list_drafts(section="blog-posts")

# Step 3: [User publishes via admin UI]

# Step 4: Verify publication
list_blog_posts()
```

### Use Case 2: Update an Existing Project
```python
# Step 1: Find the project
projects = list_flat_items(section="projects")

# Step 2: Update it
update_flat_item(
    section="projects",
    item_id="project_xyz",
    updates={"name": "Updated Project Name"}
)
```

### Use Case 3: Add Achievement for 2024
```python
# Step 1: Check if 2024 year exists
years = list_years(section="achievements")

# Step 2: List current items
items = list_year_items(section="achievements", year="2024")

# Step 3: Create draft for new achievement
create_achievements_draft(
    title="Won Hackathon",
    description="First place at XYZ Hackathon",
    date="2024-03-15"
)

# Step 4: [User publishes via admin UI]

# Step 5: Verify
list_year_items(section="achievements", year="2024")
```

### Use Case 4: Clean Up Old Drafts
```python
# Step 1: List all drafts
drafts = list_drafts(section="blog-posts")

# Step 2: Delete unwanted ones
for draft in drafts:
    if should_delete(draft):
        delete_draft(section="blog-posts", draft_id=draft["id"])
```

## 🔐 Security Features

All tools respect these security rules:

1. **Publish Protection**: Cannot set `published=true`, `status="live"`, etc.
2. **No Direct Publishing**: Must publish through admin UI
3. **Validation**: All inputs validated before API calls
4. **Error Handling**: Clear error messages for security violations

## 💡 Pro Tips

1. **Always List First**: Use list tools to get correct IDs before update/delete
2. **Partial Updates**: Only include fields you want to change
3. **Draft Workflow**: Use drafts for review before publishing
4. **Check Responses**: Always verify `ok: true` in responses
5. **Link Drafts**: Use `_linkedItemId` when editing published content

## 📖 Related Documentation

- **USAGE.md** - Detailed examples and best practices
- **QUICK_REFERENCE.md** - Quick decision tree
- **API.md** - Original API documentation
- **CHANGELOG.md** - Complete change history
- **README.md** - Installation and setup
