FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends icecast2 liquidsoap gettext-base \
 && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home radio
COPY icecast.xml.template radio.liq start.sh /radio/
RUN chmod +x /radio/start.sh

USER radio
EXPOSE 8000 8005
CMD ["/radio/start.sh"]
