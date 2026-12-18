# Shopify MCP Skills

Four skills for working a Shopify store through the [shopify-mcp](https://github.com/luckyfarnon/Shopify-MCP) server.

| Skill | What it does | Writes? |
|---|---|---|
| `shopify-mcp-setup` | Connects the server, picks minimal scopes, smoke-tests | No |
| `shopify-catalog-audit` | Finds SEO gaps, thin copy, price/SKU/status problems | No |
| `shopify-product-seo` | Rewrites product and collection copy with before/after diff | After approval |
| `shopify-content-publisher` | Creates and edits blogs, articles, pages | After approval |

## Install

Claude Code: `/plugin marketplace add alirezarezvani/claude-skills`, then install `shopify-mcp-skills`. Or copy `skills/*` into `~/.claude/skills/`.

You also need the MCP server itself. Start with the `shopify-mcp-setup` skill.

## Tool surface these skills assume

`get-products`, `get-product-by-id`, `update-product`, `get-collections`, `update-collection`, `get-pages`, `update-page`, `get-blogs`, `get-blog-by-id`, `create-blog`, `update-blog`, `get-articles`, `get-article-by-id`, `create-article`, `update-article`, `search-shopify`.

Not available in the server: customers, orders, inventory, page creation, any delete. The skills say so rather than improvising.

## Safety model

- Audit is read-only by construction.
- Every write shows old vs new and waits for a yes.
- No price, SKU, inventory or status changes during SEO passes.
- The MCP has no undo, so each write run leaves a changelog in the reply.

## Verification status

Written against the server source (tool names and input schemas read from `src/`). Not yet run against a live store: the first live run of each write path should be done on a development store.
