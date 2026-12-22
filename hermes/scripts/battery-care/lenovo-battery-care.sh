#!/usr/bin/env bash
# Modo conservación de Lenovo (ideapad_acpi): limita la carga al ~55-60 %.
# Uso:  lenovo-battery-care on|off|status
set -euo pipefail

encontrar_nodo() {
  local n
  for n in /sys/bus/platform/drivers/ideapad_acpi/VPC2004*/conservation_mode; do
    [ -e "$n" ] && { echo "$n"; return 0; }
  done
  return 1
}

NODO="$(encontrar_nodo)" || {
  echo "Este equipo no expone conservation_mode (ideapad_acpi). Nada que hacer." >&2
  exit 1
}

case "${1:-status}" in
  on)
    echo 1 > "$NODO"
    echo "Modo conservación ACTIVADO — la batería se queda en ~55-60 %."
    ;;
  off)
    echo 0 > "$NODO"
    echo "Modo conservación desactivado — cargará al 100 %."
    ;;
  status)
    estado="$(cat "$NODO")"
    [ "$estado" = "1" ] && echo "conservación: ACTIVADO (carga limitada)" || echo "conservación: desactivado (carga al 100 %)"
    ;;
  *)
    echo "Uso: $(basename "$0") on|off|status" >&2
    exit 2
    ;;
esac

for b in /sys/class/power_supply/BAT*; do
  [ -d "$b" ] || continue
  echo "  $(basename "$b"): $(cat "$b/capacity" 2>/dev/null)% · $(cat "$b/status" 2>/dev/null)"
done
