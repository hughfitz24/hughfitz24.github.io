# Minimal Blog

A simple, terminal-inspired blog built with static HTML, shared CSS, and a tiny Python build script.

## What This Repo Contains

- `index.html`: Root page with a minimal post list and intro.
- `style.css`: Shared dark, terminal-like theme for all pages.
- `blog/`: Blog source and generated pages.
  - `posts/`: Markdown source files for posts.
  - `build.py`: Python script that turns markdown posts into HTML.
  - `index.html`: Generated blog index (when posts exist).

## Writing Posts

1. Create a new markdown file in `blog/posts/`, for example `my-first-post.md`.
2. Add YAML-style frontmatter at the top:

   ```markdown
   ---
   title: My First Post
   description: Short one-line summary.
   date: 2025-12-06
   tags: dev, platform, notes
   slug: my-first-post
   ---

   Your markdown content starts here.
   ```

3. Save the file; repeat for additional posts.

## Building the Blog

From the repo root:

```bash
pip install markdown
python blog/build.py
```

This will:

- Generate one HTML file per post in `blog/` (e.g. `blog/my-first-post.html`).
- Regenerate `blog/index.html` with a list of all posts.

## Deployment

This site is static and works well with GitHub Pages or any static host:

1. Push this repo to GitHub.
2. Enable GitHub Pages for the `main` branch (or `/docs` if you move files).
3. Your site will be available at `https://<username>.github.io/portfolio` (or the repo name you choose).

## Customizing the Look

- Edit `style.css` to adjust colors, spacing, or typography.
- Header/nav/footer are shared between `index.html` and generated blog pages via the templates in `blog/build.py`.
- Keep CSS simple and low-level for the intended terminal-like aesthetic.

## Tech Stack

- HTML/CSS only at runtime (no JS required).
- Python 3 for the build step.
- `markdown` Python package for converting `.md` to HTML.

## License

MIT License – feel free to use and adapt.
