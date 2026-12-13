# QJ Lead

**A lightweight, adaptable multi-agent workflow for solo developers using OpenCode. Choose the roles you need and hand off work with versions and evidence.**

[中文](README.md) · [Workflow](.opencode/qj-lead/WORKFLOW.md) · [Contributing](CONTRIBUTING.md) · [Roadmap](ROADMAP.md)

QJ Lead consists of agent prompts, a schema design skill, collaboration rules and a requirement template for OpenCode V2. The main agent delegates through the host's subagent tools. This is not a standalone orchestration engine or a background job runner.

## Design philosophy

- **Scale the process to the task.** A small UI edit should not need a full engineering team.
- **Separate implementation, review and verification.** Do not describe an implementer's self-test as independent QA.
- **Build the smallest sufficient solution.** Every new table and abstraction needs a current requirement or a concrete correctness reason. Reviews check both omissions and unnecessary work.
- **Keep durable handoffs.** A requirement record stores the selected route, agent sessions, candidate versions, evidence, blockers and the next action.
- **Verify proportionately.** Prefer checks that establish observable behavior. Avoid repeating unrelated tests or creating tests that merely mirror implementation details.
- **Separate delivery scope from authorization.** Local work is the default endpoint. A workflow selection does not grant deployment or production access. Existing authorization remains valid within its scope.

## Roles and routes

| Agent | Responsibility |
|---|---|
| `qj-lead` | User contact, dispatch, evidence and requirement records |
| `qj-analyst` | Requirements and acceptance criteria |
| `qj-coder-a` | Design, implementation, self-tests and fixes |
| `qj-coder-b` | Independent design and code review |
| `qj-qa` | Reproduction, independent validation and regression checks |

| Route | Default roles | Typical use |
|---|---|---|
| Detailed design | Lead + Analyst + A + B + QA | New behavior, unclear rules, schema or cross-repo changes |
| Quick change | Lead + A | Small, well-defined changes |
| Bugfix | Lead + A + QA | Restore an agreed behavior |
| Single stage | Lead + the relevant specialist | Analysis, design, review or verification only |

Users can adjust the participating roles. If a full delivery has no selected route, Lead recommends one and asks once. It reuses that choice for subsequent work in scope. Single-stage requests stop after that stage.

## Getting started

Requirements: Python 3.10+ and OpenCode V2 with a working model connection. The format targets OpenCode 2.4.x. See [validation](docs/validation.md) for what has actually been tested. No provider, model ID, API key or MCP server is bundled.

Download this repository, then run from its root:

```bash
# Preview installation into an existing project
python3 scripts/install.py --target /path/to/your-project

# Apply after reviewing the preview
python3 scripts/install.py --target /path/to/your-project --apply

cd /path/to/your-project
opencode
```

Select **qj-lead** in the agent selector. `opencode debug agents` can inspect discovered agents. The installer copies only nine allowlisted bundle files, excludes private `PROJECT.md` and caches, refuses differing existing files and skips identical files. It does not modify your configuration, credentials or root `AGENTS.md`. Existing global definitions with the same IDs can affect effective settings; inspect those when adapting the workflow.

The root `opencode.json` makes qj-lead the default when trying this repository itself. That root configuration is not installed into your application.

Example prompts:

```text
Quick change, A only: change the login button text to “Continue”. Local delivery only.

Bugfix, A + B + QA: clicking Save twice creates duplicate bookmarks.
Reproduce first, then make a minimal fix. Local delivery only.

Detailed design: add bookmarks with create, remove and list operations.
Review the design before implementation. Use minimal-schema-design for storage changes.

Review only: inspect this branch against main, report concrete defects and unnecessary
design, and do not change the source.
```

Full delivery records go in `.qj-lead/requirements/`; single-stage work can return a short receipt. Copy `.opencode/qj-lead/PROJECT.example.md` to `PROJECT.md` in the same directory to describe your own commands, repositories and delivery rules. The document is optional, and must not contain secrets.

## Limits

Stage gates are prompt-based collaboration rules, not enforced runtime transitions. Static validation checks packaging and references, not business correctness or model compliance. Host settings determine actual model, permission and session behavior. A read-only instruction is not a shell sandbox. Recovery starts from saved records and rechecks the real state; it does not guarantee automatic execution replay.

The shipped workflow and agent bodies are currently in Chinese. This English README helps onboarding; an English prompt pack is a contribution opportunity. The [examples](examples/README.md) are fictional illustrations, not results from live agent evaluations.

## Contribute

Useful contributions include smaller handoffs, reproducible failure cases, session recovery, role permissions, schema design reviews and behavioral evaluations. See [CONTRIBUTING.md](CONTRIBUTING.md) and [ROADMAP.md](ROADMAP.md).

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

[MIT License](LICENSE). Built on OpenCode's [agent](https://opencode.ai/docs/agents/) and [skill](https://opencode.ai/docs/skills/) mechanisms.
