#!/bin/sh
# Renders the Icecast config from environment variables, starts Icecast,
# then runs Liquidsoap (AutoDJ) in the foreground.
set -eu

: "${SOURCE_PASSWORD:?Set SOURCE_PASSWORD in .env}"
: "${ADMIN_PASSWORD:?Set ADMIN_PASSWORD in .env}"
: "${LIVE_PASSWORD:?Set LIVE_PASSWORD in .env}"
export STATION_NAME="${STATION_NAME:-Hijos de Cali}"
export STATION_DESCRIPTION="${STATION_DESCRIPTION:-Emisora de salsa}"
export STREAM_HOSTNAME="${STREAM_HOSTNAME:-localhost}"
export ADMIN_EMAIL="${ADMIN_EMAIL:-admin@localhost}"
export MAX_LISTENERS="${MAX_LISTENERS:-100}"

HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p /tmp/icecast-log
envsubst < "$HERE/icecast.xml.template" > /tmp/icecast.xml

icecast2 -c /tmp/icecast.xml &
sleep 2

exec liquidsoap "$HERE/radio.liq"
