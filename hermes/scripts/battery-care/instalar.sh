#!/usr/bin/env bash
# Instala el límite de carga de la batería. Ejecutar UNA vez con sudo:
#   sudo bash ~/.hermes/scripts/battery-care/instalar.sh
set -euo pipefail

ORIGEN="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/lenovo-battery-care.sh"

if [ "$(id -u)" -ne 0 ]; then
  echo "Necesita root: sudo bash $0" >&2
  exit 1
fi

install -m 755 "$ORIGEN" /usr/local/bin/lenovo-battery-care
/usr/local/bin/lenovo-battery-care on

cat > /etc/systemd/system/lenovo-battery-care.service <<'UNIT'
[Unit]
Description=Limita la carga de la batería (modo conservación Lenovo)
After=multi-user.target

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/local/bin/lenovo-battery-care on

[Install]
WantedBy=multi-user.target
UNIT

systemctl daemon-reload
systemctl enable --now lenovo-battery-care.service

echo
echo "Instalado y activo. Se reaplica en cada arranque."
echo "Comprobar:      lenovo-battery-care status"
echo "Cargar al 100%: sudo lenovo-battery-care off   (temporal, hasta el próximo arranque)"
echo "Quitar del todo: sudo systemctl disable --now lenovo-battery-care.service"
