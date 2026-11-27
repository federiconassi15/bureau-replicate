# Publishing V4 / PULSE

The local V4 archive contains the actual Python application, standalone installer, four test files and original documentation. Import it into this repository without replacing the project showcase.

The publishing helper distributed alongside the archive uses Git and the authenticated GitHub CLI. It imports the verified source, runs the 36-test suite, updates the README, pushes a commit and creates the v4.0.0 release with the ZIP and installer assets, explicitly marking it latest.

Requirements: Git, Python 3.10+, GitHub CLI, access to this repository. Authenticate using gh auth login; never share your token.

Alternatively, after importing and pushing the original archive contents, create the release using:

```bash
gh release create v4.0.0 bureau-replicate-v4-arch.zip install-bureau-v4.sh --repo federiconassi15/bureau-replicate --target main --title "Bureau 4.0.0 — PULSE" --notes-file RELEASE_NOTES.md --latest
```

The release is not published until the command succeeds. Do not create a documentation-only release and represent it as the actual application.
