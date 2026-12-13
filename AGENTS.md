# Contributing agents

This repository contains the portable QJ Lead workflow, not a business application. Read README.md and CONTRIBUTING.md before changing it. Keep the five public agent IDs stable. Keep shared workflow rules in `.opencode/qj-lead/WORKFLOW.md` and role-specific guidance in the agent files.

Do not introduce machine-specific paths, credentials, private infrastructure, mandatory model providers, or claims of successful behavioral evaluation without actual execution. The installer must preserve existing target content and reject conflicting or symlinked destinations. Update both READMEs when user-facing behavior changes.

Use `python3 scripts/validate.py` and `python3 -m unittest discover -s tests -v`. Tests validate packaging and installer behavior; they do not prove that a model follows the workflow. Business-session artifacts belong in ignored `.qj-lead/` and must not be copied into public examples without anonymization.
