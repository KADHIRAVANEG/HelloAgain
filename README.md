# Local HTTP service

A small Python service with two JSON endpoints and no application dependencies.

## Start

With Docker and Docker Compose running, start the service from this directory.
The first build may download the Python base image.

```sh
docker compose up --build --wait
```

```sh
docker compose ps                         # web should show healthy
curl -fsS http://127.0.0.1:8080/health    # {"status": "ok"}
curl -fsS http://127.0.0.1:8080/hello     # {"message": "Hello, world!"}
```

Use `docker compose down` when finished.

## Test

Run `python3 -m unittest -v` with Python 3.10 or later. The tests exercise
HTTP request parsing, response status codes, and JSON bodies in memory.

With the local service running, run the recovery check. It briefly interrupts
the service.

```sh
sh verify-recovery.sh
```

The script sends a termination signal through the container's init process.
It passes when the same container's restart count increases, Docker reports it
healthy again, and the host can reach `/health` on port 8080.

## If the service stops responding

Check `docker compose ps` and `docker compose logs --tail=50 web`. If the
container is running but unhealthy, capture the logs and try
`docker compose restart web`, then check `/health` again. Docker's restart
policy reacts to process exits. The HTTP probe reports unhealthy status when
the process stays up but stops serving requests.

With more time, I'd run the Compose crash-recovery check in CI so changes to
the container setup get tested on every pull request.

## Optional Vercel demo

Import the GitHub repository as a Vercel project with the repository root as
the project directory. The root URL redirects to `/api/hello`, and
`/api/health` returns the same JSON as the local health endpoint. Both
functions reuse the Docker service's response code.

Use Docker Compose on your laptop to verify container health and restart
behavior. The Vercel demo shows the HTTP responses.
