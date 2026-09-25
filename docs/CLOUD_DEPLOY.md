# Cloud Deployment Guide

## Recommended portfolio deployment

The repository includes a Render Blueprint at the repository root. Render supports Blueprint-based infrastructure-as-code for connected services/databases and exposes a generated `onrender.com` URL for a public web service.

### Architecture

```text
                         ┌───────────────────────┐
                         │  Public FastAPI Web    │
                         │  Dashboard + /docs     │
                         └───────────┬───────────┘
                                     │ private network
                         ┌───────────▼───────────┐
                         │       MLflow           │
                         │ private + persistent   │
                         │ artifact disk          │
                         └───────────┬───────────┘
                                     │
                              ┌──────▼──────┐
                              │  Postgres   │
                              │ ML metadata │
                              │ API audit   │
                              └─────────────┘
                                     ▲
                                     │
                           scheduled trainer
```

### Deployment steps

1. Push the project to a GitHub repository.
2. In Render, choose **New → Blueprint** and connect the repository.
3. Render reads `render.yaml` and proposes the public API, private MLflow service, scheduled trainer and Postgres database.
4. Keep the generated API key secret.
5. Deploy the Blueprint.
6. Open the API service URL and visit `/`.
7. Visit `/docs` to demonstrate the typed API contract.
8. The scheduled training container runs the same Python pipeline used locally.
9. After a model is registered, use the admin reload endpoint with the generated API key to force the API cache to refresh.

### Important cloud behavior

The public API contains a deliberately bounded demo fallback so the first public deployment can render a working portfolio demo before the first registry-backed training run finishes. This fallback should be disabled in a real production environment.

### After first deployment

```bash
curl https://YOUR-SERVICE.onrender.com/health/ready
curl https://YOUR-SERVICE.onrender.com/api/v1/model
```

To reload the registry-backed model:

```bash
curl -X POST \
  -H "X-API-Key: YOUR_GENERATED_API_KEY" \
  https://YOUR-SERVICE.onrender.com/api/v1/model/reload
```

The deployment guide intentionally does not store your generated URL in Git. Add it to `RESUME_SNIPPET.md` after the service is created.
