# Ports and Security

Recommended ports:

- `8001`: cloud model serving endpoint, OpenAI-compatible API.
- `8000`: optional benchmark/control backend.
- `3000`: optional dashboard frontend.

Do not expose unauthenticated model endpoints directly to the public internet. Prefer one of:

- SSH tunnel: `ssh -L 8001:localhost:8001 user@cloud-server`
- Cloud firewall allowlist for your IP.
- Reverse proxy with authentication and TLS.
- Private VPC access.

Local laptop dashboard mode can connect to the tunnel at:

```env
OPENAI_COMPATIBLE_BASE_URL=http://localhost:8001/v1
```
