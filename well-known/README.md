These files are served from the website, not from this repo:

- `agent-skills/index.json` -> https://www.paubox.com/.well-known/agent-skills/index.json
- `agent-skills/<skill>.tar.gz` -> https://www.paubox.com/.well-known/agent-skills/<skill>.tar.gz
- `mcp.json` -> https://www.paubox.com/.well-known/mcp.json

Serve the JSON files as `application/json` and the `.tar.gz` bundles as `application/gzip`, all with permissive CORS and support for `GET` and `HEAD`. List `index.json` and `mcp.json` in https://www.paubox.com/llms.txt. Copy the whole `agent-skills/` folder to the site together: `index.json` carries a SHA-256 digest of each bundle, and agents reject a bundle that doesn't match.

Don't edit `agent-skills/` by hand. It's generated from `skills/` by `scripts/build_well_known.py` (the Agent Skills Discovery RFC v0.2.0 format). Run `python3 scripts/build_well_known.py` after changing a skill. CI fails a pull request whose generated files are stale, and rebuilds them on `main` if a push skips the step.

There's no settled standard for the shape of `.well-known/mcp.json` yet, so ours is descriptive. Revisit it when the MCP registry or the spec settles on one. When real OAuth ships on mcp.paubox.com, change `auth` to `["oauth2", "header:x-paubox-api-key"]`.
