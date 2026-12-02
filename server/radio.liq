# Hijos de Cali - AutoDJ + live input
#
# - Plays everything in /music on shuffle, 24/7, with crossfades.
# - New files dropped into /music are picked up automatically.
# - When a DJ connects to the live input (port 8005, mount "live"),
#   the live show takes over; when they disconnect, the AutoDJ returns.

settings.log.stdout.set(true)
settings.log.file.set(false)

source_password = environment.get("SOURCE_PASSWORD")
live_password = environment.get("LIVE_PASSWORD")
station_name = environment.get("STATION_NAME")
station_description = environment.get("STATION_DESCRIPTION")

# AutoDJ
music = playlist(mode="randomize", reload_mode="watch", "/music")
music = crossfade(duration=3., music)

# Live input for a DJ using BUTT, Mixxx, etc.
live = input.harbor("live", port=8005, password=live_password)

radio = fallback(track_sensitive=false, [live, music])
radio = mksafe(radio)

output.icecast(
  %mp3(bitrate=128),
  host="127.0.0.1",
  port=8000,
  password=source_password,
  mount="radio.mp3",
  name=station_name,
  description=station_description,
  genre="Salsa",
  radio
)
