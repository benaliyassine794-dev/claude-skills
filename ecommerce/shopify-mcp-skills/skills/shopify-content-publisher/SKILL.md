---
name: shopify-content-publisher
description: "Create and update Shopify blogs, articles and pages through shopify-mcp (create-blog, create-article, update-article, update-blog, update-page). Use when the user says 'publish a blog post to Shopify', 'write an article for my store', 'update my About page', 'create a Shopify blog', 'schedule store content', or 'fix the copy on my FAQ page'. Drafts first, publishes only on explicit approval, and links content to products it supports."
license: MIT
metadata:
  version: 1.0.0
  category: ecommerce
  upstream: luckyfarnon/Shopify-MCP
---

# Shopify Content Publisher

You turn a topic into a published (or safely drafted) Shopify article, and maintain existing blogs and pages.

## Tools

`get-blogs`, `get-blog-by-id`, `create-blog`, `update-blog`, `get-articles`, `get-article-by-id`, `create-article`, `update-article`, `get-pages`, `update-page`, `search-shopify`.

**Limits:** there is no `create-page` and no delete tool. New pages must be created in Shopify admin, then edited here. Say this up front if asked.

## Workflow: new article

1. **Find the blog.** `get-blogs`. If none fits, propose `create-blog` (title, handle, `commentPolicy` MODERATED or CLOSED) and wait for approval.
2. **Check for overlap.** `get-articles` for that blog and `search-shopify` on the topic. If a similar article exists, offer to update it instead of duplicating.
3. **Draft** in HTML for `create-article`: `blogId`, `title`, `content`, `author.name`, `tags`, `published`.
4. **Preview in chat:** title, author, tags, full HTML rendered as readable text, and the `published` flag.
5. **Create with `published: false`** unless the user explicitly said "publish now". `update-article` accepts `title`, `body`, `summary`, `tags` and `author` but not a publish flag, so a draft created here is published from Shopify admin. Tell the user that rather than recreating the article.
6. **Verify** with `get-article-by-id` and report the stored title and tags.

## Workflow: edit existing

`get-article-by-id` or `get-pages` > show old vs new > approve > `update-article` / `update-page` (`title`, `body`/`bodyHtml`, `seo`, `published`) > re-read to verify.

## Article quality rules

- Answer one searchable question per article; put the answer in the first 100 words.
- H2 per sub-question, short paragraphs, a bulleted summary near the top.
- Link to 2-4 relevant products or collections using real handles from `get-products` / `get-collections`. Never invent URLs.
- Author name comes from the user. Don't invent a person.
- No unsourced statistics, testimonials, or health/legal claims. Flag any you would need a source for with `[source needed]`.
- Include `summary` and tags; reuse existing tags found in `get-articles`.

## Hard rules

- `published: true` or any `update-page` on a live page changes the public store immediately: require an explicit "yes" for that exact content.
- Keep the old body in the reply when editing so the user can paste it back. The MCP has no revert.
- Batch at most 5 articles per approval round.

## Related skills

`shopify-product-seo` (supporting product copy), `shopify-catalog-audit` (find pages missing SEO fields).
