# Paubox Skills

Agent skills and an MCP server for [Paubox](https://www.paubox.com), HIPAA compliant, HITRUST r2 certified email for healthcare. The skills follow the [Agent Skills](https://agentskills.io) format, and the repo works as a plugin for Claude Code, Cursor, Gemini, Grok Build, and any [Agent Plugins](https://agent-plugins.org) client.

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

You sign in the first time Claude uses a Paubox tool: a "Configure Paubox" page opens, you click **Sign In with Paubox**, and an admin of your Paubox account approves the connection. To sign in right away instead, run `/mcp`, choose **paubox** and select **Authenticate**.

Gemini CLI:

```bash
gemini extensions install https://github.com/Paubox/paubox-skills
```

The extension loads both skills and the Paubox MCP server. Run `/mcp auth paubox` to Sign In with Paubox. Antigravity CLI can import it as a plugin.

Grok Build:

```bash
grok plugin install paubox --trust
```

Or type `/marketplace` in Grok Build, select **paubox** and press `i`. The plugin installs both skills and the Paubox MCP server, and the Sign In with Paubox page opens the first time Grok uses a Paubox tool.

`npx skills add` installs the skills only. To use the MCP tools with it, add the server to your client as well: `https://mcp.paubox.com/mcp`.

## Skills

| Skill | What it covers | Source |
| :-- | :-- | :-- |
| [`paubox`](./plugins/paubox/skills/paubox) | Paubox Email API, SDKs, MCP server, CLI and SMTP: setup and sending domains, sending with idempotent retries, status, webhooks, receiving, errors | Authored here |
| [`hipaa-email`](./plugins/paubox/skills/hipaa-email) | Healthcare email best practices: what Paubox encryption already covers (PHI in subjects, bodies and attachments), and what still matters: sending to the right recipient, BAAs including with AI providers, TLS opt-out, marketing authorization, SPF/DMARC, untrusted inbound mail | Authored here |

Planned: `paubox-setup` (built from [`setup.md`](./setup.md)), `migrate-to-paubox`, `paubox-agent-inbox`, `paubox-forms`, and `paubox-cli` (to be synced from the CLI repo).

## Files served from paubox.com

These files are the source of the agent-facing files on paubox.com. Edit them here, not in HubSpot. HubSpot proxies each URL to a file in File Manager under `agent-files/`; until a sync is in place, after a change merges, replace that file with the one from this repo.

| File | Served at | HubSpot file |
| :-- | :-- | :-- |
| [`setup.md`](./setup.md) | https://www.paubox.com/setup.md | `agent-files/setup.txt` |
| [`pricing.md`](./pricing.md) | https://www.paubox.com/pricing.md | `agent-files/pricing.txt` |
| [`llms.txt`](./llms.txt) | https://www.paubox.com/llms.txt | `agent-files/llms.txt` |

`pricing.md` and `llms.txt` are Engineering-owned facts files: pb_agent_visibility grades AI answers against them. Prices must match the pricing pages and billing.

## Talks

Written talks that go with these skills:

- [Paubox Email API, Anywhere: One Integration Playbook for Every Environment](./talks/2026-12-no-humans-allowed-paubox-email-api-anywhere.md), Hoala Greevy, No Humans Allowed, December 2026. Its material is folded into the `paubox` skill.

## MCP server

The plugin registers Paubox's hosted MCP server at `https://mcp.paubox.com/mcp` (streamable HTTP). On first connect, your client shows a Paubox configuration form where you click Sign In with Paubox or enter an Email API key. The key travels with the connection, not through the model. Tools cover email (with idempotent sends), scheduling, sending domains, receiving, forms, marketing and webhooks. See the [MCP docs](https://docs.paubox.com/mcp-server/index.md).

## Plugin manifests

- Agent Plugins standard: `plugin.json` and `mcp.json` at the root, skills in `plugins/paubox/skills/`
- Claude Code: `.claude-plugin/`
- Cursor: `.cursor-plugin/`
- Grok Build: `plugins/paubox/` with its `.claude-plugin/plugin.json`, listed in the [xAI plugin marketplace](https://github.com/xai-org/plugin-marketplace) pinned to a commit SHA. After a release, open a PR there to bump the `sha`
- Gemini Agent (Gemini Team and Enterprise): `.gemini-plugin/plugin.json`, with the MCP server in `.mcp.json`. Keep `.mcp.json` and `mcp.json` pointing at the same endpoint
- Gemini CLI: `gemini-extension.json` and `GEMINI.md` at the root. `skills` at the root is a symlink to `plugins/paubox/skills/`, because Gemini CLI only loads skills from a root `skills/` folder. Listed in the [Gemini CLI extension gallery](https://geminicli.com/extensions/) through the `gemini-cli-extension` repo topic

## Prerequisites

- A Paubox account (the free tier includes 300 emails a month and a BAA): https://www.paubox.com/pricing/paubox-email-api
- An Email API key, or a Paubox MCP connection approved with Sign In with Paubox. An agent can add and verify the sending domain itself (see `plugins/paubox/skills/paubox/references/setup.md`) and test from the sandbox sender `onboarding@paubox.dev` before the domain is verified. The agent setup guide at https://www.paubox.com/setup.md covers the same flow

## HIPAA note

Paubox's BAA covers email delivery. If you put PHI into an AI assistant's context, you need a BAA with that AI provider too.

## Privacy

The plugin itself collects nothing. It loads two skills and registers Paubox's hosted MCP server at `https://mcp.paubox.com/mcp`; your Paubox API key is entered in the connector's sign-in form and sent only to that server. Paubox's privacy policy: https://www.paubox.com/privacy-policy

## Feedback

Report problems with these skills by opening an issue in this repository, or email support@paubox.com. Never include PHI, recipient addresses or message content.

## License

Apache License 2.0. See [LICENSE](./LICENSE) and [NOTICE](./NOTICE).
