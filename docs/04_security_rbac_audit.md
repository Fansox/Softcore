# 04 Security RBAC Audit
- Roles MVP: Owner, Viewer.
- Owner-only: identity approvals, VRP generation.
- Audit log entries for approvals and important workflow actions.
- Idempotency enforced by DB unique constraints.
- Least privilege + no secrets in repo.
