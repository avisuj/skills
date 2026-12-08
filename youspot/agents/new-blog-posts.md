# New blog posts

> **Lives in YouSpot only.** Handle `@new-posts-on-blog-avisuj-com` · Custom, triggered · When the blog's home page changes

**When a new post appears on my blog, saves it to the graph as a web link with the full text and a short summary.**

## Why it exists

The blog is where I write about what matters most. Having each post in the graph means monthly reviews and other agents can read it without scraping the site.

## Each run

- Fires when YouSpot's page watch sees the blog's post list change
- Reads each new post and saves it with full text, named by its title
- Records title, date and a two-line summary

## Data

| | |
|---|---|
| Reads | The blog |
| Writes | One web link per post |
| Delivers | Notifications are off; results stay on the run page. |

## Rules it has learned

- Says nothing when there's no new post
- A post dropping off the home page is list rollover, not deletion

## How the skills use it

The [month in review](../../skills/month-in-review/) uses your blog as an enrichment source; the saved posts make that easy.

## Make your own

Point the page watch at your own blog or newsletter. See [Building your own](README.md#building-your-own).
