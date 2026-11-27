import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { glob } from 'astro/loaders';

const archives = defineCollection({
  loader: glob({
    pattern: '**/*.md',
    base: './src/content/archives'
  }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    date: z.coerce.date(),
    tags: z.array(z.string()).default([]),
    draft: z.boolean().optional().default(false),
    ogImage: z.string().optional()
  })
});

const projects = defineCollection({
  loader: glob({
    pattern: '**/*.md',
    base: './src/content/projects'
  }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    repo: z.string().url().optional(),
    url: z.string().url().optional(),
    /** square image in public/, shown at 128×128 next to the card (use a 256×256 file) */
    icon: z.string().optional(),
    /** link to a blog post about the project, e.g. /blog/my-post */
    post: z.string().optional(),
    tags: z.array(z.string()).default([]),
    order: z.number().default(100),
    draft: z.boolean().optional().default(false)
  })
});

export const collections = { archives, projects };
