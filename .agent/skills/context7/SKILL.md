---
name: context7
description: Fetch current, version-aligned library documentation and configure Context7 MCP with the ctx7 CLI. Use when the user mentions Context7 or ctx7, needs current library or framework documentation, verifies API signatures or configuration against a specific version, or asks to set up Context7 for an AI coding agent.
---

# Context7

Use the official `ctx7` CLI to retrieve current documentation before implementing version-sensitive library or framework behavior.

## Run the CLI

Prefer one-off execution without changing the global environment:

```bash
npx ctx7@latest <command>
```

Use `ctx7` directly when it is already installed. Ask before any global installation.

## Fetch documentation

1. Resolve the library unless the user supplied an ID in `/org/project` or `/org/project/version` format:

   ```bash
   npx ctx7@latest library nextjs "How to configure authentication middleware"
   ```

2. Select the most relevant result using name similarity, description fit, documentation coverage, source reputation, and benchmark score. Ask when the choice remains ambiguous.

3. Fetch documentation with the exact ID, including the leading `/`:

   ```bash
   npx ctx7@latest docs /vercel/next.js "How to configure authentication middleware"
   ```

4. When the project or request names a version, pass it with `--tag`:

   ```bash
   npx ctx7@latest docs /vercel/next.js "How to configure middleware" --tag 16.2.9
   ```

5. Ground API names, signatures, examples, and configuration in the returned documentation. State the selected library ID and version when it affects the answer. If coverage is insufficient, say so instead of guessing.

Use a cross-library search when no library ID is needed:

```bash
npx ctx7@latest search "How to stream an OpenAI response from a Next.js route"
```

Add `--json` for structured output or `--language <language>` to prioritize examples in the implementation language.

## Query discipline

- Make each query specific and limited to one topic.
- Include the user's intent and relevant version or language details.
- Never include credentials, personal data, proprietary code, or other sensitive information in queries.
- Make at most three library-resolution calls and three documentation calls per question. Use the best available result and disclose remaining uncertainty rather than looping.
- Do not invent library IDs or skip resolution unless the user supplied a valid ID.

## Configure Context7 MCP

```bash
npx ctx7@latest setup
npx ctx7@latest login
npx ctx7@latest whoami
```

Most documentation commands work without login. Setup requires authentication unless the appropriate non-interactive authentication option is supplied. Prefer OAuth or an injected `CONTEXT7_API_KEY` environment variable for higher rate limits; never echo or commit credentials.

## Official references

Read only the reference needed for the active task:

- [Documentation commands and selection rules](https://github.com/upstash/context7/blob/master/skills/context7-cli/references/docs.md)
- [MCP setup and client configuration](https://github.com/upstash/context7/blob/master/skills/context7-cli/references/setup.md)
- [Context7 project](https://github.com/upstash/context7)
