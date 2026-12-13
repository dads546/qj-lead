# Security

Do not post credentials, private source code, production identifiers or personal data in public issues. For a suspected disclosure, notify the repository owner through a private channel available on their GitHub profile before sharing reproduction details publicly.

This project distributes prompts and local installer scripts. It does not store model credentials, host an API or implement a permission sandbox. Agent instructions are not security enforcement. Configure actual tool access and environment boundaries in your host and target project.

The installer refuses differing files and symlinked destination components. It is intended for a local project you control, not a concurrently modified or hostile shared filesystem. Review the installation preview. Runtime records under `.qj-lead/` and project-specific `PROJECT.md` are ignored by default; Git ignore rules do not sanitize files already tracked elsewhere.
