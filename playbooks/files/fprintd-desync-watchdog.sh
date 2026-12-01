#!/usr/bin/bash
# Restarts fprintd when the goodix538d driver desyncs its protocol with the
# sensor's MCU after a verify cancel: fprintd then fails every later verify
# instantly instead of waiting for a touch, for the rest of the lock
# session. It shows either as "Invalid ACK/protocol command" or, during the
# identify that starts an enrollment (fprintd's duplicate check), as
# "Command timed out: 0x32" followed by "Didn't excpect an ACK" (sic, the
# driver's spelling); then every enrollment fails the same way until fprintd
# restarts. (The lock screen's own retry loop is Omarchy's business: it
# backs off and restarts fprintd on resume.)
set -uo pipefail

RESTART_COOLDOWN=10

journalctl -u fprintd -f -n0 -o cat \
  | grep --line-buffered -E "Invalid (ACK|protocol) command|Didn't excpect an ACK" \
  | while read -r _; do
      echo "fprintd-desync-watchdog: restarting fprintd (goodix538d protocol desync)"
      systemctl restart fprintd.service
      sleep "$RESTART_COOLDOWN"
    done
