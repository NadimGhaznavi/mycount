#!/usr/bin/env bash
# Require operator staging before changing local accounts.
set -euo pipefail
umask 022

if [[ ${1:-} == --help ]]; then
    printf 'Usage: sudo scripts/install.sh\nInstall only after BMOps delivery and operator migration.\n'
    exit 0
fi
[[ $# == 0 && $EUID == 0 ]] || { printf 'Run scripts/install.sh as root, without arguments.\n' >&2; exit 1; }
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
command -v systemctl >/dev/null
command -v systemd-analyze >/dev/null
command -v cron >/dev/null
command -v runuser >/dev/null
python3 -B - <<'PY'
import sys
import venv
import ensurepip
if sys.version_info < (3, 11):
    raise SystemExit('MyCount requires Python 3.11 or later.')
PY
python3 -B - <<'PY'
from pathlib import Path
from mycount.constants.DDbMgr import DDbMgr
if not all((Path(DDbMgr.DIRECTORY) / name).is_file() for name in ("ca.pem", "resource_id", "value", "catalog")):
    raise SystemExit("BMOps database delivery required before installation.")
PY

mapfile -t settings < <(python3 -B - <<'PY'
from mycount.constants.DMyCount import DMyCount
print(DMyCount.BASE_DIR)
print(DMyCount.SERVICE_USER)
PY
)
install_dir=${settings[0]}
account=${settings[1]}
getent group "$account" >/dev/null || groupadd --system "$account"
getent passwd "$account" >/dev/null || useradd --system --gid "$account" \
    --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin "$account"
install -d -m 755 -- "$install_dir"

exec scripts/install-services.sh
