# Paubox Skills

Agent skills and an MCP server for [Paubox](https://www.paubox.com), HIPAA compliant email for healthcare. The skills follow the [Agent Skills](https://agentskills.io) format, and the repo works as a plugin for Claude Code, Cursor, and any [Agent Plugins](https://agent-plugins.org) client.

## Install

```bash
npx skills add Paubox/paubox-skills
```

Claude Code:

```bash
/plugin marketplace add Paubox/paubox-skills
/plugin install paubox@paubox-skills
```

The plugin installs the skills and registers the Paubox MCP server in one step.

## Skills

| Skill | What it covers | Source |
| :-- | :-- | :-- |
| [`paubox`](./skills/paubox) | Paubox Email API, SDKs, MCP server and CLI: sending, status, webhooks, receiving, errors and retries | Authored here |
| [`hipaa-email`](./skills/hipaa-email) | Healthcare email best practices: what Paubox encryption already covers (PHI in subjects, bodies and attachments), and what still matters: sending to the right recipient, BAAs including with AI providers, TLS opt-out, marketing authorization, SPF/DMARC, untrusted inbound mail | Authored here |

Planned: `paubox-setup` (synced from https://www.paubox.com/setup.md), `migrate-to-paubox`, `paubox-agent-inbox`, `paubox-forms`, and `paubox-cli` (to be synced from the CLI repo).

## MCP server

The plugin registers Paubox's hosted MCP server at `https://mcp.paubox.com/mcp` (streamable HTTP). On first connect, your client shows a Paubox configuration form where you enter an Email API key. The key travels with the connection, not through the model. Tools cover email, scheduling, receiving, forms, marketing and webhooks. See the [MCP docs](https://docs.paubox.com/mcp-server/index.md).

## Plugin manifests

- Agent Plugins standard: `plugin.json` and `mcp.json` at the root, skills in `skills/`
- Claude Code: `.claude-plugin/`
- Cursor: `.cursor-plugin/`

## Prerequisites

- A Paubox account (the free tier includes 300 emails a month and a BAA): https://www.paubox.com/pricing/paubox-email-api
- A verified sending domain and an Email API key, or follow the agent setup guide at https://www.paubox.com/setup.md

## HIPAA note

Paubox's BAA covers email delivery. If you put PHI into an AI assistant's context, you need a BAA with that AI provider too.

## Feedback

Agents and humans can report problems with these skills, the MCP server, or the CLI to agent-feedback@paubox.com.

## License

Apache License 2.0. See [LICENSE](./LICENSE) and [NOTICE](./NOTICE).
