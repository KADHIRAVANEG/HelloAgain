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

To check crash recovery, start the service, give it at least 10 seconds to run,
then run the commands below. The signal sent from inside the container causes
its init process to terminate the Python process. Docker should restart the same
container. The restart count should increase and the final request should return
`{"status": "ok"}`.

```sh
container=$(docker compose ps -q web)
before=$(docker inspect --format '{{.RestartCount}}' "$container")
docker compose exec -T web sh -c 'kill -TERM 1'
for attempt in 1 2 3 4 5 6 7 8 9 10; do
  after=$(docker inspect --format '{{.RestartCount}}' "$container")
  health=$(docker inspect --format '{{.State.Health.Status}}' "$container")
  if [ "$after" -gt "$before" ] && [ "$health" = healthy ]; then
    break
  fi
  sleep 1
done
test "$after" -gt "$before" && test "$health" = healthy &&
  curl -fsS http://127.0.0.1:8080/health
```

## If the service stops responding

Check `docker compose ps` and `docker compose logs --tail=50 web`. If the
container is running but unhealthy, capture the logs and try
`docker compose restart web`, then check `/health` again. Docker's restart
policy reacts to process exits. The HTTP probe reports unhealthy status when
the process stays up but stops serving requests.

With more time, I'd run the Compose crash-recovery check in CI so changes to
the container setup get tested on every pull request.
