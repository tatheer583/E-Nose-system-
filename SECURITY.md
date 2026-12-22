# Security and privacy

For sensitive issues, use **Report a vulnerability** in the repository's Security tab if available. Otherwise, request a private reporting channel from the maintainer without posting sensitive details publicly. Include the affected revision, impact and minimal reproduction with synthetic data. Do not share API keys, personal recordings or system credentials.

## Operational boundaries

- The default development server listens on loopback. The API has no user accounts. Anyone who can reach it can read stored telemetry.
- Set `ENOSE_WRITE_KEY` before exposing ingestion beyond a trusted local environment. Keep the key on the server and senders. Client-supplied source names are metadata.
- Protect network deployments with HTTPS, access controls and request limits. Use an isolated development database for tests.
- Store credentials outside the repository. Keep local recordings under `experiments/` and protect database backups.
- The classifier fits from synthetic or trusted CSV inputs. The current service does not load legacy pickle files.

For deployment details see [Storage and configuration](docs/deployment.md).
