#!/bin/sh
# Run from the project directory with the local service already running.
set -eu

container=$(docker compose ps -q web)
if [ -z "$container" ]; then
    echo "Start the service with docker compose up --build --wait." >&2
    exit 1
fi

address=$(docker compose port web 8000)
health_url="http://$address/health"
curl -fsS --max-time 2 "$health_url" >/dev/null
before=$(docker inspect --format '{{.RestartCount}}' "$container")

# Let Docker register a successful start before simulating a process exit.
echo "Simulating a process exit in 10 seconds."
sleep 10
docker compose exec -T web sh -c 'kill -TERM 1'

for attempt in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do
    after=$(docker inspect --format '{{.RestartCount}}' "$container")
    health=$(docker inspect --format '{{.State.Health.Status}}' "$container")
    if [ "$after" -gt "$before" ] && [ "$health" = healthy ]; then
        curl -fsS --max-time 2 "$health_url"
        printf '\nRecovery verified. Restart count went from %s to %s.\n' "$before" "$after"
        exit 0
    fi
    sleep 1
done

echo "Recovery timed out. Run docker compose ps and docker compose logs --tail=50 web." >&2
exit 1
