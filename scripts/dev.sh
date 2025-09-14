#!/usr/bin/env bash
set -euo pipefail
CMD=${1:-up}
pushd infra >/dev/null

case "$CMD" in
  up)
    docker compose up -d
    echo -e "\nAPI: http://localhost:8000 (try /healthz)\n"
    ;;
  down)
    docker compose down
    ;;
  logs)
    docker compose logs -f
    ;;
  rebuild)
    docker compose build --no-cache
    docker compose up -d
    ;;
  *)
    echo "Usage: ./scripts/dev.sh [up|down|logs|rebuild]"
    ;;
esac

popd >/dev/null
