# Stage 0 change log

- Created v2/stage-0 from original main; keep this same branch for all later stages.
- Add pyproject.toml, uv.lock, .python-version, package marker, .env.example and ignore rules.
- Add disposable contract probes and a guard for v1 diagnostics.
- Add Linux/Windows Stage 0 CI with read-only token and pinned action commits.
- Preserve v1 application, tests, Dockerfile, requirements and history. New pytest config
  targets only v2 contract probes so a v1 diagnostic must use an exact isolated archive.
- No application/domain implementation, release, new repository, live adapter, trading,
  deployment or main modification. No automatic tagging.
- Later separate MCP-Crypto-Server-v2 publication requires explicit owner authorization
  after all mandatory gates. Preserve relevant history and attribution.
