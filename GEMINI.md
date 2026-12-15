# Paubox

This extension connects the Paubox MCP server (`https://mcp.paubox.com/mcp`) and loads two skills: `paubox` (Email API, MCP server, CLI, SMTP, SDKs) and `hipaa-email` (healthcare email best practices). Use the `paubox` skill whenever the user mentions Paubox.

- If Paubox tools fail with an authentication error, tell the user to run `/mcp auth paubox`. A browser opens to Sign In with Paubox, and an admin of their Paubox account approves the connection.
- No tool takes an API key as a parameter. Never ask the user to paste a key into the chat.
- Paubox's BAA covers email delivery. If PHI goes into the model's context, the user also needs a BAA with their AI provider.
- Docs: https://docs.paubox.com/llms.txt
