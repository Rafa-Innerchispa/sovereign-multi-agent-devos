# Public origin recovery — 2026-12-04

The Cloudflare origin :8230 was down. The legacy application exposes mission, approval, telemetry and WebSocket routes without authentication. Do not start src/app.py on a public interface.

Serve src/public_app.py with Uvicorn on the existing origin. This isolated presentation does not import the execution backend, credentials, MongoDB or cloud clients. It preserves the bilingual dashboard layout while explicitly marking operations, inference, telemetry and benchmarks unavailable. All operational HTTP requests return 403 and WebSockets close before acceptance. Search indexing is disabled for this operational console; commercial sites are unaffected.

Tests: python -m unittest discover -s tests -v. No physical actions, inference calls or notifications are used.

The old private backend remains unchanged. Restoring interactive operations requires a separate authenticated design and authorization, not merely an Approve button.

Rollback: stop inneros-sovereign-devos-public.service; this restores the prior down origin. No shared tunnel, DNS, database or other service change is required.
