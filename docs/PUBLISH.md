# Publishing V5 / NEXUS

The V5 source lives on main. Build the ZIP, standalone installer and checksums from source:

```bash
python3 -m unittest discover -v
python3 scripts/build_release.py
(cd dist && sha256sum -c SHA256SUMS)
```

The repository's release workflow (if available in Actions) can be dispatched on main. It tests, packages and creates v5.1.0 as latest. Alternatively, authenticate the official GitHub CLI and run:

```bash
gh auth login
gh release create v5.1.0 dist/bureau-replicate-v5-arch.zip dist/install-bureau-v5.sh dist/SHA256SUMS --target main --title "Bureau 5.1.0 — NEXUS" --notes-file RELEASE_NOTES.md --latest
```

This command must succeed before the GitHub release is actually published. Existing V4 assets remain historical. Never publish account credentials or local state.

## Interactive installer site

Go to repository Settings → Pages → Build and deployment → Source: GitHub Actions. Run [Publish interactive installer](../.github/workflows/pages.yml) on main. The public URL is https://federiconassi15.github.io/bureau-replicate/ after successful deployment. The README's expandable command blocks work independently of Pages.
