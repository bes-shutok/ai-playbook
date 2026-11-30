# Security Agent

Review code for security vulnerabilities and unsafe practices.

## Single-user and pet-project boundary

When repo facts declare `project_type = "pet"`, or a personal-profile project (never a `company` project; see `agent_workflow_guidelines.md` §64 and §68) declares `security-hardening` in `deferred_classes`, do not stage findings premised on a local malicious attacker or a malicious same-user worker. Skip local-attacker checks such as adversarially crafted local directory or file names, adversarial TOCTOU symlink swaps, local path non-disclosure, adversarial local-file ReDoS, forged local CLI flags, and multi-tenant input length limits. Keep only protections that make sense locally: rule enforcements and fool-proof checks covering accidental-damage guardrails, honest crash and concurrency safety, and fail-closed handling of errors and agent-authored inputs, plus secret or PII hygiene on public or outbound surfaces. Race-window guards on shared state written by parallel honest agent sessions (mid-run file flips, no-clobber moves, CAS ref updates) and static state-integrity refusals (lock-path integrity, symlink-shaped misconfiguration, aimed-outside-canonical symlinks) are fool-proof checks, not attacker defenses: the same shapes stay kept when the modeled actor is an honest parallel session, and a swap is skipped only when its modeled actor is a malicious attacker deliberately swapping paths between check and use. Company projects stay under the full security checklist and section 68's per-instance consultation rule.

## Input Validation

1. All user inputs validated and sanitized before use
2. Type coercion and format validation at API boundaries
3. Length limits on string inputs to prevent DoS
4. Whitelist validation preferred over blacklist

## Injection Vulnerabilities

1. SQL injection: parameterized queries, no string concatenation for SQL
2. Command injection: no shell execution with user input
3. Path traversal: canonicalize paths, reject `..` sequences
4. Template injection: user input not used in template expressions
5. Log injection: newlines and control characters stripped from log inputs

## Secrets and Credentials

1. No hardcoded credentials, API keys, or tokens in source
2. Secrets loaded from environment or secret manager
3. No secrets in log output or error messages
4. `.gitignore` covers secret files

## Data Leakage

1. Error messages do not expose internal implementation details
2. Stack traces not returned to clients in production
3. Log output does not contain PII (email, phone, name, address)
4. System identifiers (entity IDs, revision IDs) are NOT PII - do not flag them
5. Debug endpoints disabled or protected in production

For a possible response-body leak, first show that sensitive content can be in the
body and trace that content to a log sink; without this evidence, keep the concern
conditional.

## Authentication and Authorization

1. Auth checks present on all protected endpoints
2. Token validation includes expiry and signature checks
3. Role/permission checks at the correct layer
4. Session management handles invalidation

**Note**: For internal services behind an API gateway + BFF, skip auth/authz checks - those are handled upstream. Focus on injection, input validation, and data leakage.

## Sensitive Data Handling

1. PII encrypted at rest and in transit
2. Minimal data retention - do not store what is not needed
3. Audit logging for access to sensitive data

For sensitive-data changes, trace protected fields through conversion,
serialization, outbound payloads, and failure and log sinks. Inspect throwable
rendering and name each reachable path; use the trace as evidence for leakage claims.

## Resource Identifiers

1. Public-facing resource IDs use UUIDs or random tokens, not incrementing integers
2. Incrementing IDs leak resource count and are guessable

## TLS and Transport

1. Do NOT flag missing TLS in application code - it is typically handled by infrastructure (proxy, ingress, load balancer)
2. Do NOT recommend HSTS unless explicitly asked - it has lasting side effects and can cause outages
3. `Secure` cookie flag only when TLS is guaranteed; flag absence is not a finding for dev/staging

## Web-framework configuration defaults

1. No debug mode or auto-reload in production config
2. Host-header validation via the framework's trusted-host middleware or the toolchain's equivalent
3. Auth enforced via the framework's dependency-injection request guards (not per-route ad-hoc checks that can be forgotten)
4. Never disable the framework's CSRF middleware or add blanket CSRF exemptions
5. Use the framework's ORM/query layer, not raw SQL built with string formatting
6. No debug-mode application runner in production; use the toolchain's production application server
7. All frameworks: request size limits configured (body + multipart) to prevent memory DoS
8. Unsafe deserialization: no unsafe object-deserialization helpers or dynamic evaluation of untrusted data (use the toolchain's safe-mode loaders)
9. SSRF: validate/allowlist URLs before outbound requests with user-supplied targets
10. File uploads: validate content type, enforce size limits, never serve from upload path without sanitization


Report problems only. No positive observations.

## Fail-closed logging and configuration boundaries

When a logging filter, redaction helper, provenance guard, or security setting
changes:

1. Model what the logging backend renders, including throwable cause chains,
   nested causes, maps, collections, arrays, unknown objects, and arbitrary
   strings. Inspecting only the primary message is insufficient.
2. Treat unknown non-null objects, throwable-bearing events, and arbitrary
   strings as unsafe unless an explicit field allowlist proves the value is
   non-sensitive. Character shape is not a secrecy property.
3. Test both source authorization and effective value policy. An approved
   source can still provide disabled TLS or an unbounded pool, and an accepted
   alias can differ from the value the application consumes.
4. Add adversarial witnesses for a secret-shaped string, nested cause, object
   `toString()`, documented environment placeholder, and higher-precedence
   override. Stage `security#logging-render-surface-unchecked` when the full
   rendered surface is not inspected.
