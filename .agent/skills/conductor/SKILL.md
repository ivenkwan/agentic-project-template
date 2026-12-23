---
name: conductor
description: Create, run, monitor, manage, and review durable Conductor workflows and AI agents, including SDK-native agents, framework integrations, MCP tools, workers, human approval, schedules, and remote A2A agents. Use when the user mentions Conductor OSS or Orkes, durable execution, agent or workflow orchestration, workflow retries or signals, agent deployment, or production-readiness review of a Conductor definition.
---

# Conductor

Build and operate durable agents and workflows with the official Conductor CLI, SDKs, and native task types.

## Resolve the environment

1. Use `conductor` when it is already on `PATH`.
2. Otherwise, use `npx --yes @conductor-oss/conductor-cli ...` for one-off commands. Ask before any global npm installation.
3. Verify the CLI and server before making changes:

   ```bash
   conductor --version
   conductor workflow list
   ```

4. Use `CONDUCTOR_SERVER_URL` for a remote server. Probe without credentials first. Treat an unauthenticated server as OSS and a server returning 401/403 as Enterprise/Orkes; do not infer the flavor from its hostname.
5. Keep Conductor access credentials in injected environment variables or the CLI's protected profile flow. Keep LLM-provider keys on the server: environment variables for OSS and integrations for Orkes.

If neither the CLI nor npx is available, use the official fallback REST procedure linked below rather than inventing API calls.

## Choose the implementation path

- **Agent request:** Default to a Conductor SDK agent. Ask which language when it is not specified: Python, TypeScript, Java, or C#. Support an existing LangChain, LangGraph, OpenAI Agents, Google ADK, Vercel AI, Claude Agent SDK, LangChain4j, or Semantic Kernel implementation through the appropriate official bridge.
- **Declarative workflow request:** Use native Conductor tasks and write the definition as JSON.
- **Operation without a native task:** Name the closest native task considered, ask which language to use, consult the current official SDK documentation, and scaffold an idempotent worker with a pinned SDK version.

Before scaffolding an agent or worker, consult the current official SDK reference. Do not rely on remembered package names, versions, or APIs.

## Build agents safely

1. Set an explicit `provider/model` and turn limit on every SDK agent.
2. Require deterministic approval for tools with side effects. Never treat a model-generated chat reply as approval.
3. Test tool behavior and approval gates before deployment, using offline tests where supported.
4. Follow the lifecycle: local run for iteration, deployment for a named agent, and a serving process for required tools or passthrough frameworks.
5. After planning or deployment, inspect required workers. State which workers are required and which process will serve them; a missing worker can leave an execution scheduled indefinitely.
6. Invoke a deployed agent from a workflow with an `AGENT` task. Use `agentType` only for a supported execution mode, never for a framework name.
7. Distinguish an approval gate from a question. Answer a gate with an explicit approve or deny operation; answer a question by resuming the same execution with the requested prompt.

## Create or update workflows

1. Check the native task catalog before writing HTTP, inline scripts, or custom workers.
2. Prefer native tasks for common operations:

   | Need | Preferred task |
   |------|----------------|
   | LLM chat | `LLM_CHAT_COMPLETE` |
   | MCP discovery or invocation | `LIST_MCP_TOOLS` / `CALL_MCP_TOOL` |
   | Human approval | `HUMAN` |
   | Delay or external signal | `WAIT` |
   | Parallel branches | `FORK_JOIN` / `FORK_JOIN_DYNAMIC` |
   | Conditional branch | `SWITCH` |
   | Conditional loop | `DO_WHILE` |
   | JSON transformation | `JSON_JQ_TRANSFORM` |
   | Child workflow | `SUB_WORKFLOW` / `START_WORKFLOW` |
   | Agent invocation | `AGENT` |

3. Do not replace native LLM tasks with direct HTTP calls to model providers. Use the server's provider configuration and native observability, retry, and authentication behavior.
4. Write workflow JSON to a file and create it with:

   ```bash
   conductor workflow create workflow.json
   ```

5. On every create or update, list all `SIMPLE` tasks and verify their task definitions:

   ```bash
   conductor task list --json
   ```

   For each unregistered task, warn that the workflow can hang and offer to create the task definition or scaffold a matching worker.
6. Execute and inspect the result before claiming success. Summarize the workflow ID, status, timestamps, and any failed task with its reason and retry count.

## Review and optimize

1. Load the workflow definition and the task definitions for its `SIMPLE` tasks; timeout and retry behavior may live on the task definition.
2. Apply the official optimization checklist and group findings as `CRITICAL`, `WARN`, and `INFO`.
3. Check worker availability, retries, timeouts, secrets, approval gates, agent bounds, native-task usage, and idempotency.
4. Propose fixes one at a time and do not apply unrelated changes silently.

## Guardrails

- Never print, commit, or ask users to paste credentials into chat. Do not read credential-bearing CLI profile files directly.
- Ask before global installations, creating integrations, deleting saved connections, or other consequential environment changes.
- Use `--json` when available and preserve structured error details.
- Ask for missing essentials such as the target workflow, required input, or non-default server before executing.
- Never report a deployment, execution, approval, or retry as completed without observing the result.

## Official references

Read only the references needed for the active task:

- [Setup and authentication](https://github.com/conductor-oss/conductor-skills/blob/main/skills/conductor/references/setup.md)
- [CLI command index](https://github.com/conductor-oss/conductor-skills/blob/main/skills/conductor/references/cli-index.md)
- [Agent architecture and lifecycle](https://github.com/conductor-oss/conductor-skills/blob/main/skills/conductor/references/agents.md)
- [Agent SDK and framework patterns](https://github.com/conductor-oss/conductor-skills/blob/main/skills/conductor/references/agent-sdks.md)
- [Workflow definition schema](https://github.com/conductor-oss/conductor-skills/blob/main/skills/conductor/references/workflow-definition.md)
- [Worker patterns](https://github.com/conductor-oss/conductor-skills/blob/main/skills/conductor/references/workers.md)
- [Optimization checklist](https://github.com/conductor-oss/conductor-skills/blob/main/skills/conductor/references/optimization.md)
- [Fallback REST procedure](https://github.com/conductor-oss/conductor-skills/blob/main/skills/conductor/references/fallback-cli.md)
- [Examples and complete upstream skill](https://github.com/conductor-oss/conductor-skills/tree/main/skills/conductor)
