# HelloAgain

[![Verify](https://github.com/KADHIRAVANEG/HelloAgain/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/KADHIRAVANEG/HelloAgain/actions/workflows/verify.yml)

HelloAgain is a tiny Python HTTP service built for the SafeAI take-home.
It runs locally in Docker Compose, serves two JSON endpoints, and includes a
script that checks whether the container recovers after the service exits.

## Run locally

You’ll need Docker with Compose and `curl`. The first build may download the
Python base image. From the root of this repository, run:

```sh
docker compose up --build --wait
```

Compose waits for the HTTP health check to pass. The service listens on
`127.0.0.1:8080` on your machine.

```sh
docker compose ps
curl -fsS http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8080/hello
```

| Endpoint | Expected response |
| --- | --- |
| `GET /health` | `200 OK` with `{"status": "ok"}` |
| `GET /hello` | `200 OK` with `{"message": "Hello, world!"}` |

When finished, run `docker compose down`.

If port 8080 is already in use, choose another port at startup.

```sh
HELLOAGAIN_PORT=8081 docker compose up --build --wait
curl -fsS http://127.0.0.1:8081/health
```

## Verify recovery

Start the service, then run the check below. It briefly interrupts the local
service.

```sh
sh verify-recovery.sh
```

The script sends a termination signal to the container’s init process, which
forwards it to Python. Compose configures Docker’s `unless-stopped` restart
policy to bring the service back after the process exits. The script prints
`Recovery verified` after the same container’s restart count increases, Docker
reports it healthy again, and `/health` answers from the host.
It uses the port published by Compose.

![Terminal output showing a healthy container, a successful health response after restart, and a restart count that increased from zero to one.](docs/images/docker-recovery.png)

## Run the tests

Run `python3 -m unittest -v` with Python 3.10 or later. The tests cover the
JSON responses and status codes of both endpoints, the `404` for an unknown
path, and matching responses from the Vercel handlers.

GitHub Actions runs these tests and the Docker recovery check on changes to
`main` and on pull requests.

## If the service stops responding

Start with `docker compose ps` and `docker compose logs --tail=50 web`.
A running process that stops answering the probe shows up as `unhealthy`.
The restart policy reacts to process exits. If the container stays up and
unhealthy, capture its logs, run `docker compose restart web`, and check
`/health` again.

**What I’d alert on.** Probe the published `/health` endpoint from the host
every 10 seconds. Alert after three consecutive timeouts or non-200 responses.
This catches a process that is still running but can’t serve requests, while
giving a short restart time to recover.

## Optional Vercel demo

[Open the live API demo](https://helloagain-chi.vercel.app/). Run either
endpoint to see its HTTP status and JSON response. The raw responses are
available at `/api/hello` and `/api/health`.

![HelloAgain live demo displaying the greeting endpoint’s HTTP 200 status and JSON response.](docs/images/live-demo.png)

To deploy your own demo, import the repository into Vercel with the **Other**
preset and the repository root as the project directory. The page is served
from `public/`. The functions reuse the response code from the Docker
service. Run Compose locally to verify container recovery.

## With more time

I’d put two instances behind a local reverse proxy and send requests during
an update to check whether any are dropped.
