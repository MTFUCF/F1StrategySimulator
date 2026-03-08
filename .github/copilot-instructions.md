# copilot-instructions.md

## Purpose
This repository follows strict engineering, security, and maintainability standards. All contributions generated with GitHub Copilot must comply with the rules below.
Copilot should prioritize secure, reusable, scalable, and well-documented solutions.

---

## 1. General Engineering Principles

### Must
- Use parameters or configuration files for all environment-specific values.
- Include a README with:
  - Purpose
  - Setup steps
  - Dependencies
  - Required permissions
- Apply consistent naming conventions.
- Store all code in the approved shared repository (ADO/Git).
- Design for reusability and scalability.
- Include logging and structured error handling.
- Use version control for all artifacts.
- Require peer review before merging to main.
- Follow semantic versioning (MAJOR.MINOR.PATCH) for all released artifacts.
- Include a CHANGELOG.md for all modules and workflows that reach v1.0+.

### Non-Starters
- Hardcoded values or secrets.
- Missing documentation.
- Ad hoc or inconsistent naming.
- Personal/untracked storage.
- One-off, non-replicable solutions.
- Silent failures.
- Deprecated libraries or frameworks.
- Merging directly to main without a pull request.

---

## 2. Authentication & Access Patterns

### Must
- Use Managed Identity whenever available.
- Use OAuth 2.0 when MI is not supported.
- Store secrets in Azure Key Vault.
- Apply least privilege (granular RBAC and scopes).
- Document authentication and required permissions in README.
- Rotate secrets and certificates on a defined schedule; document rotation policy.
- Use Conditional Access policies where applicable.
- Validate token expiry and handle refresh logic explicitly.

### Non-Starters
- Basic Auth, legacy protocols, or app passwords.
- Hardcoded credentials.
- Owner/Contributor roles unless explicitly required and justified.
- Long-lived tokens or credentials without expiry.
- Shared service accounts across multiple solutions.

---

> **Note:** Domain-specific standards for Logic Apps, Scripts, KQL, AI Agents, and IaC
> have been moved to scoped instruction files in `.github/instructions/` and are loaded
> automatically when working with relevant file types.

---

## 3. Cost & Resource Governance

### Must
- Apply Azure resource tags consistently: environment, owner, cost center, project.
- Set budget alerts for all non-production subscriptions.
- Design for auto-shutdown or scale-to-zero for non-production resources.
- Document estimated monthly cost in README for any provisioned infrastructure.
- Include a cost-impact assessment in pull requests that add or resize resources.
- Use reserved instances or savings plans where long-term usage is predictable.

### Non-Starters
- Resources deployed without cost center or owner tags.
- Always-on non-production environments without justification.
- No budget alerts on subscriptions.
- Oversized SKUs without documented justification.

---

## 4. Testing & Quality Gates

### Must
- All pull requests must pass automated linting and static analysis before review.
- Include unit tests for all functions containing business logic.
- Maintain minimum 70% code coverage for scripts and modules.
- Run integration tests against a non-production environment before merging.
- Use pre-commit hooks to catch secrets, formatting issues, and syntax errors early.
- Document test cases and expected outcomes alongside the code.

### Non-Starters
- Merging untested code to main.
- Skipping linting or static analysis.
- Tests that only pass in the author's local environment.
- Committing secrets caught by pre-commit hooks and bypassing them with `--no-verify`.

---

## 5. Incident & Change Management

### Must
- Link every pull request to a change ticket or work item.
- Include rollback steps in the README or deployment runbook for all production changes.
- Notify the relevant team channel when deploying to production.
- Document known limitations and open issues in README or a dedicated ISSUES.md.
- Post-incident: update runbooks and documentation within 5 business days.

### Non-Starters
- Untracked production changes.
- Deployments with no rollback plan.
- Silently breaking changes with no communication.

---

## Copilot Guidance

When generating code:
- Default to secure authentication patterns.
- Never suggest hardcoded secrets.
- Always include logging and error handling.
- Prefer modular, reusable structures.
- Include comments explaining intent.
- When unsure, choose the most secure and maintainable option.
- Always suggest pinned dependency versions.
- Always include dry-run or what-if options for destructive operations.
- Flag any suggestion that requires elevated permissions with an inline comment.
- Prefer built-in platform features over custom code where equivalent functionality exists.
- Refer to scoped instruction files in `.github/instructions/` for domain-specific guidance (IaC, KQL, scripts, Logic Apps, AI agents).

**Security, consistency, and reusability are non-negotiable.**