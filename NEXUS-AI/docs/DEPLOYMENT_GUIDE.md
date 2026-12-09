# Deployment guide

Local deployment is the supported demonstration setup. Use Docker Compose from the project root. The API image creates `/app/data` for its SQLite volume; the web image runs the Vite development server and is not a production static build.

For real deployments: use PostgreSQL with migrations and backups; serve a built frontend from a production web server; configure a reachable API origin and explicit CORS allowlist; terminate TLS; use managed secrets; replace shared-key middleware with OIDC/JWT and backend RBAC; add consent/retention enforcement, persistent audit events, rate limits, request-size limits at the proxy, monitoring and recovery procedures. Configure a writable, access-controlled model artifact store. Validate all measures with a security review before real data is loaded.

Environment variables: `DATABASE_URL`, `DEMO_SEED`, `NEXUS_API_KEY`, and frontend `VITE_API_URL`. The `.env.example` contains non-secret defaults only.
