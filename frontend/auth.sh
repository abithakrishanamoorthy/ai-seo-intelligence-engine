#!/bin/sh
# Refuses to start without a password, so the app is never exposed unprotected.
if [ -z "$APP_PASSWORD" ] || [ "${#APP_PASSWORD}" -lt 12 ]; then
  echo "APP_PASSWORD must be set and at least 12 characters long" >&2
  exit 1
fi
htpasswd -bcB /etc/nginx/.htpasswd "${APP_USER:-admin}" "$APP_PASSWORD"
