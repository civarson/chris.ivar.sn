# chris.ivar.sn

Source for [chris.ivar.sn](https://chris.ivar.sn), my personal site: projects and a blog.

Built with [Astro](https://astro.build), React and Tailwind CSS v4, and deployed to GitHub Pages by GitHub Actions on every push to `main`.

## Editing content

| What | Where |
| --- | --- |
| Name, bio, contact links, site metadata | `public/0user.json` |
| Blog posts (served at `/blog`) | `src/content/archives/*.md` |
| Projects | `src/content/projects/*.md` |
| Colours and fonts | `src/styles/global.css` |

### Blog post front matter

```yaml
---
title: Post title
description: One-line summary shown in the list.
date: 2026-11-26
tags: [rust, homelab]
draft: false   # true hides it from the build
---
```

### Project front matter

```yaml
---
title: ShippingLabelCraft
description: One or two sentences.
repo: https://github.com/civarson/shippinglabelcraft   # optional
url: https://example.com                               # optional; used as the card link if set
tags: [rust]
order: 1          # lower comes first
draft: false
---
```

## Local development

Requires Node.js and pnpm.

```bash
pnpm install
pnpm dev        # http://localhost:4321
pnpm build      # outputs to dist/
pnpm build:clean  # clears Astro's content cache first (use after deleting posts)
```

## Credits

Theme based on [wqqz.dev](https://github.com/imwqqz/wqqz.dev) by imwqqz, used under the MIT License (see `LICENSE`).
Fonts: [IBM Plex Sans](https://github.com/IBM/plex) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), both under the SIL Open Font License, self-hosted via Fontsource.
