# Hijos de Cali

A complete, self-hosted internet radio station: **Hijos de Cali, emisora de salsa**.

Everything here is free and open source. The only things that can cost money are the
server it runs on and music licences (see the last section).

## For listeners

Open the page and tap the record. That's the whole interface.

To see it: open `index.html`, or turn on GitHub Pages
(Settings → Pages → Deploy from a branch → `main`, folder `/ (root)`).
Until a real stream is connected, the page plays three short demo loops.

## Put the station on air

On any Linux server with Docker (or your own computer, to try it):

```bash
./setup.sh
```

It creates random passwords, starts the station and prints the addresses:

- Stream: `http://SERVER:8000/radio.mp3`
- Now playing: `http://SERVER:8000/status-json.xsl`
- Admin: `http://SERVER:8000/admin/` (user `admin`; passwords are in `.env`)

**Add music:** copy MP3 files into the `music/` folder. They join the rotation automatically.

**Go live with a microphone:** in [BUTT](https://danielnoethen.de/butt/) or Mixxx add an Icecast
server with your server's address, port `8005`, mount `live`, user `source`, and the
`LIVE_PASSWORD` from `.env`. The live show takes over while connected, and the music
returns when the DJ disconnects.

**Connect the page to the station:** there is one setting, at the top of the script in `index.html`:

```js
const STREAM_URL = "https://radio.yourdomain.com/radio.mp3";
```

The stream must be **https** when the page is (GitHub Pages is), or browsers block it.
The simplest way is Caddy in front of port 8000, which gets the certificate by itself:

```
radio.yourdomain.com {
    reverse_proxy localhost:8000
}
```

## How it works

```
music/ ──> Liquidsoap (shuffle + crossfade) ──┐
DJ with BUTT/Mixxx ──> live input :8005 ──────┼──> Icecast :8000/radio.mp3 ──> index.html / any radio app
```

| Path | What it is |
| --- | --- |
| `index.html`, `fonts/` | The player page (static, no build step, no external requests) |
| `setup.sh`, `docker-compose.yml`, `server/` | The station: Icecast (stream server) + Liquidsoap (AutoDJ and live input) |
| `music/` | Three short computer-generated demo loops so it plays out of the box |
| `tools/make_demo_tracks.py` | The script that generated those loops |
| `docs/Hijos-de-Cali-guia.pdf` | Guide in Spanish: what's needed, costs, and the legal steps for Brandon, Florida |

Each listener at 128 kbps uses about 58 MB per hour. `MAX_LISTENERS` in `.env`
(default 100) caps concurrent listeners so a small server's bandwidth isn't exhausted.

## What has been tested

Icecast 2.4.4 and Liquidsoap 2.2.4 (the same Ubuntu 24.04 packages the Dockerfile installs)
were run with these exact config files. Verified: the AutoDJ stream, the status endpoint,
live takeover and return to the AutoDJ, rejection of a wrong live password, and the page in
Chrome at desktop and phone sizes in both demo and live modes.

Not yet verified: building the Docker image itself, and the Caddy/HTTPS step.

## Before playing real salsa records

Broadcasting commercial recordings requires music licences, and the rules depend on the
country the station operates from (in the US: SoundExchange plus ASCAP, BMI, SESAC and GMR;
in Colombia: SAYCO and ACINPRO). Hosting does not include them. Confirm the current
requirements with those organisations before going on air.

## Want a control panel?

[AzuraCast](https://www.azuracast.com/) is a free, open-source suite that wraps this same
Icecast + Liquidsoap stack in a web dashboard (playlists, schedules, DJ accounts, statistics).
This repo is the minimal version, so every moving part is visible.

Fonts: Shrikhand and Instrument Sans, both under the SIL Open Font License (see `fonts/`).
