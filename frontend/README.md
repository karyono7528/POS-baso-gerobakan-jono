# Baso Gerobakan Jono — Frontend

Svelte 5/SvelteKit client for the POS and operations API. The frontend is JavaScript-only and contains no backend credentials.

## Run locally

```powershell
Copy-Item .env.example .env
npm install
npm run dev
```

Set `PUBLIC_API_BASE_URL` to the backend origin (default `http://localhost:8000`). The API must allow the frontend origin through CORS. All API requests use the `/api/v1` contract.

## Checks

```powershell
npm test
npm run check
npm run build
```

The app expects the API response shapes described in `../docs/PRD_Baso_Gerobakan_Jono_Implementation_Ready_V1.1.md`. Money values are integer rupiah. QRIS confirmation is a cashier assertion only; it is not gateway verification.
