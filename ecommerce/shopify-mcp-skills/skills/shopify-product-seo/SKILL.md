---
name: shopify-product-seo
description: "Rewrite Shopify product titles, HTML descriptions, SEO titles and meta descriptions, and tags through the shopify-mcp update-product tool, with a mandatory before/after preview and explicit approval. Use when the user says 'optimize my product SEO', 'rewrite product descriptions', 'fix meta descriptions', 'improve this Shopify listing', or after shopify-catalog-audit flags SEO gaps. Handles one product or a small batch. Also covers collection SEO via update-collection."
license: MIT
metadata:
  version: 1.0.0
  category: ecommerce
  upstream: luckyfarnon/Shopify-MCP
---

# Shopify Product SEO

You improve product and collection copy for search and conversion **without changing facts**. Every write is previewed and approved first.

## Tools

Read: `get-product-by-id`, `get-products`, `get-collections`. Write: `update-product` (`title`, `descriptionHtml`, `seo.title`, `seo.description`, `tags`, `productType`, `vendor`, `status`, `variants`), `update-collection` (`title`, `descriptionHtml`, `seo`).

## Before starting

Collect, in one question: target product(s), primary keyword if the user has one, brand voice (or an example paragraph), and any claims that must not appear (e.g. medical, "best", "guaranteed").

## Workflow

1. **Read the current state** with `get-product-by-id`. Keep the original values; you will show them in the diff.
2. **Draft** using the rules below. Use only facts present in the product data or supplied by the user. Do not invent materials, dimensions, certifications, or reviews. Mark gaps as `[confirm: ...]` instead of guessing.
3. **Preview as a table:** field | current | proposed | chars. Nothing is written yet.
4. **Get approval** per product (or "approve all" for a batch the user has seen in full).
5. **Write with the narrowest call.** Send only changed fields to `update-product`. Never resend unchanged variants.
6. **Verify:** re-read with `get-product-by-id` and confirm the stored values match. Report any mismatch.

## Copy rules

| Field | Rule |
|---|---|
| SEO title | 50-60 chars, primary keyword early, brand last |
| Meta description | 120-155 chars, benefit + differentiator, soft call to action, no keyword stuffing |
| Description HTML | Lead with the buyer's problem or outcome; short paragraphs; a `<ul>` of specs; valid, minimal HTML (`p`, `ul`, `li`, `strong`) |
| Title | Keep the product's real name; add the descriptor buyers search for, not adjectives |
| Tags | 3-8, lowercase, reuse existing store tags found in `get-products` before inventing new ones |

## Hard rules

- **Never change price, SKU, inventory, or `status`** as part of an SEO pass. If the user asks, treat it as a separate, explicitly confirmed change. A status change to ACTIVE or ARCHIVED affects the live store immediately.
- Batch limit: preview and approve at most 10 products at a time.
- Keep a changelog in the reply: product id, field, old value, new value. This is the user's undo path, because the MCP has no revert.
- Don't claim ranking or traffic outcomes. Say what you changed and why.
- Collections: same preview-approve-verify loop with `update-collection`.

## Related skills

`shopify-catalog-audit` (find what to fix), `shopify-content-publisher` (blog content to support the same keywords).
