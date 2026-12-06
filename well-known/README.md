These two files are served from the website, not from this repo:

- `agent-skills/index.json` -> https://www.paubox.com/.well-known/agent-skills/index.json
- `mcp.json` -> https://www.paubox.com/.well-known/mcp.json

Serve both as `application/json` with permissive CORS, and list both in https://www.paubox.com/llms.txt.

There's no settled standard for the shape of `.well-known/mcp.json` yet, so ours is descriptive. Revisit it when the MCP registry or the spec settles on one. When real OAuth ships on mcp.paubox.com, change `auth` to `["oauth2", "header:x-paubox-api-key"]`.
