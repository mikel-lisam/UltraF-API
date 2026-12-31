# Studio Collections

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Collections group saved requests so you can organize, reuse, and share sets of API calls. This guide
covers creating collections, managing requests within them, and importing collections from other
tools.

## Table of Contents

- [Overview](#overview)
- [Creating Collections](#creating-collections)
- [Adding Requests](#adding-requests)
- [Organizing Requests](#organizing-requests)
- [Managing Collections](#managing-collections)
- [Storage](#storage)
- [Importing Collections](#importing-collections)

## Overview

Collections are containers for saved requests. They let you:

- **Group** related requests (e.g., "User API", "Admin API")
- **Reuse** requests without re-composing them
- **Share** request sets with your team
- **Run** requests together as a suite

## Creating Collections

1. Open the **Collections** page in the Studio
2. Click **Create Collection**
3. Enter a name and description

```
Collections
┌──────────────────────────────────────────┐
│ + Create Collection                       │
├──────────────────────────────────────────┤
│ ● User API                                │
│   GET /users, POST /users, GET /users/{id}│
├──────────────────────────────────────────┤
│ ● Admin API                               │
│   GET /admin/stats, POST /admin/users     │
└──────────────────────────────────────────┘
```

## Adding Requests

Save a request from the Explorer to a collection:

1. Compose the request in the Explorer
2. Click **Save** (or **Save to Collection**)
3. Choose the target collection

The request is stored with its full configuration — method, URL, headers, body, and auth.

## Organizing Requests

Within a collection, requests can be grouped and ordered:

### Request folders

Group related requests into folders within a collection:

```
User API
├── Read
│   ├── List users       (GET /users)
│   └── Get user         (GET /users/{id})
├── Create
│   └── Create user      (POST /users)
└── Update
    └── Update user      (PUT /users/{id})
```

### Request ordering

Requests run in the order they appear within a collection, which is useful when running a suite
that depends on prior requests (e.g., creating a resource before reading it).

## Managing Collections

### View a collection

Open a collection to see its saved requests. Each request shows its method, URL, and last-used
status.

### Edit a request

Open a saved request to edit it. Changes are saved to the collection.

### Delete a request or collection

- **Delete a request** — removes it from the collection
- **Delete a collection** — removes the collection and all its requests

### Rename

Rename collections and requests to keep them organized as your API grows.

## Storage

Collections are stored in **SQLite** by the Studio backend. This keeps them local to your
development environment and easy to back up.

The Studio API exposes full CRUD operations for collections:

| Operation | Endpoint |
| --- | --- |
| List collections | `GET /studio/collections` |
| Create collection | `POST /studio/collections` |
| Read a collection | `GET /studio/collections/{id}` |
| Update a collection | `PUT /studio/collections/{id}` |
| Delete a collection | `DELETE /studio/collections/{id}` |

### Backing up collections

Since collections are in SQLite, back up the Studio database file to preserve your collections
across restarts.

## Importing Collections

### Import from Postman

Use the integration helpers to import a Postman collection. This converts Postman request
definitions into Studio collections:

1. Export your Postman collection as JSON
2. Use the Studio's import helper to convert and create the collection

### Manual import

For simple cases, create collections manually in the Studio UI or via the Studio API.

## Summary

- **Collections** group saved requests for organization, reuse, and sharing
- **Create** collections from the Collections page
- **Save** requests from the Explorer into collections
- **Organize** requests with folders and ordering
- Collections are **stored in SQLite** with full CRUD via the Studio API
- **Import** from Postman or create manually

See [Studio](studio.md) for the full Studio guide, [Studio API Explorer](studio-api-explorer.md) for
composing requests, and [Studio Environments](studio-environments.md) for variables in requests.
