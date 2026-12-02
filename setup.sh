#!/bin/sh
# One command to put the station on air:  ./setup.sh
# - creates .env with random passwords the first time
# - builds and starts the station with Docker
# - prints the addresses and the password for going live
set -eu
cd "$(dirname "$0")"

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker is not installed. Install it first: https://docs.docker.com/engine/install/"
  exit 1
fi

newpass() { LC_ALL=C tr -dc 'A-Za-z0-9' < /dev/urandom | head -c 20; }

if [ ! -f .env ]; then
  sed -e "s/^SOURCE_PASSWORD=.*/SOURCE_PASSWORD=$(newpass)/" \
      -e "s/^ADMIN_PASSWORD=.*/ADMIN_PASSWORD=$(newpass)/" \
      -e "s/^LIVE_PASSWORD=.*/LIVE_PASSWORD=$(newpass)/" \
      .env.example > .env
  chmod 600 .env
  echo "Created .env with new random passwords."
fi

docker compose up -d --build

echo
echo "Hijos de Cali is on air."
echo "  Listen:      http://localhost:8000/radio.mp3"
echo "  Now playing: http://localhost:8000/status-json.xsl"
echo "  Admin:       http://localhost:8000/admin/   (user: admin)"
echo "  Go live:     server port 8005, mount 'live', user 'source'"
echo "Passwords are in the .env file in this folder."
echo "Add music by copying MP3 files into the music/ folder."
