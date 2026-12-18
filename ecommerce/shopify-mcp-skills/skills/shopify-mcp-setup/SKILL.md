---
name: shopify-mcp-setup
description: "Connect Claude to a Shopify store through the shopify-mcp server and verify it works. Use when the user says 'connect Shopify', 'set up Shopify MCP', 'shopify-mcp not working', 'Shopify access token', 'missing Admin API scopes', or when any Shopify tool call fails with an auth, scope or domain error. Covers custom-app creation, required scopes, Claude Desktop / Claude Code config, and a read-only smoke test. Run this before the other shopify-* skills."
license: MIT
metadata:
  version: 1.0.0
  category: ecommerce
  upstream: luckyfarnon/Shopify-MCP
---

# Shopify MCP Setup

You get a user from zero to a verified, working `shopify-mcp` connection with the fewest steps, and you never ask them to paste a token into chat.

## Tools the server exposes

`get-products`, `get-product-by-id`, `update-product`, `get-collections`, `update-collection`, `get-pages`, `update-page`, `get-blogs`, `get-blog-by-id`, `create-blog`, `update-blog`, `get-articles`, `get-article-by-id`, `create-article`, `update-article`, `search-shopify`.

Not exposed, despite what the upstream README implies: customers, orders, inventory levels, page creation, deletes of any kind. Say so when asked instead of attempting a workaround.

## Workflow

1. **Check what already works.** If `get-products` (limit 1) succeeds, setup is done. Skip to step 5.
2. **Create a custom app** in Shopify admin: Settings > Apps and sales channels > Develop apps > Create an app.
3. **Grant only the scopes the user needs:**

| Goal | Scopes |
|---|---|
| Read-only audits | `read_products`, `read_content` |
| Edit products and collections | add `write_products` |
| Publish blogs, articles, pages | add `write_content` |

   Start read-only. Add write scopes when the user first asks for an edit.
4. **Configure the server.** The token goes in the user's config, never in chat.

```json
{
  "mcpServers": {
    "shopify": {
      "command": "npx",
      "args": ["shopify-mcp", "--accessToken", "<TOKEN>", "--domain", "<shop>.myshopify.com"]
    }
  }
}
```

   Claude Code: `claude mcp add shopify -- npx shopify-mcp --accessToken <TOKEN> --domain <shop>.myshopify.com`. Environment variables work too (`SHOPIFY_ACCESS_TOKEN`, `MYSHOPIFY_DOMAIN`); check the upstream README for the exact names in the installed version.
5. **Smoke test, read-only:** call `get-products` with `limit: 1`, then `get-blogs` with `limit: 1`. Report shop domain, product count seen, and which scopes the results imply.

## Failure map

| Symptom | Likely cause | Fix |
|---|---|---|
| 401 / "Invalid API key" | Wrong or revoked token | Reinstall the custom app, copy the new Admin API token |
| 403 / "Access denied for ..." | Scope missing | Add the scope in the app config, reinstall the app |
| Domain / DNS error | Used storefront domain | Use `<shop>.myshopify.com` |
| Tool not found | Old package version | `npx shopify-mcp@latest` |
| Empty `get-blogs` | Store has no blog | Normal; `create-blog` first |

## Rules

- Never print, log, or echo the token. If the user pastes one, tell them to rotate it.
- Never enable write scopes "just in case".
- Verify with a read call before declaring success.

## Related skills

`shopify-catalog-audit` (first thing to run once connected), `shopify-product-seo`, `shopify-content-publisher`.
