# Contributing to zamr

Thanks for helping make this the best Android modules repository! 👍

## How to add a new module

1. Create `modules/<id>/track.json` (see template below).
2. Push a PR — the `check-updates` workflow will pick up the source and keep the module updated automatically.

### `track.json` template

```json
{
  "id": "example-module",
  "name": "Example Module",
  "author": "Upstream Author",
  "description": "What this module does.",
  "homepage": "https://github.com/author/example-module",
  "update_to": "https://github.com/author/example-module.git",
  "license": "GPL-3.0",
  "category": "Customization",
  "version": "1.0.0"
}
```

### Rules

- **Direct release assets only** — use GitHub/GitLab release ZIPs, never `github.io` or self-hosted links.
- **Real metadata** — prefer version/versionCode from the upstream `module.prop`; don't invent values.
- **Compatibility** — only set Magisk/KernelSU/APatch tags you can verify from the upstream README.
- **Licenses** — state the license when known; otherwise use `Unknown`. Never guess.
- **JSON validity** — validate with `python3 -m json.tool`.

## Reporting issues

- Use the provided issue templates (Bug report / Module request).
- Include the module ID, workflow run link, or browser info when relevant.

## Code style

- Python scripts in `.github/` follow PEP 8, use `argparse`, and are `py_compile` clean.
- Workflows: name steps clearly, keep permissions minimal (`contents: write` only where needed).
- Landing page (`index.html`): plain JavaScript, no external dependencies.

## Testing

Before opening a PR, run:

```bash
python3 -m py_compile .github/*.py
python3 .github/gen_badges.py --root .
```
