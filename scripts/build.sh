#!/bin/bash
# For a disposable Gentoo container only.
[[ -f /.dockerenv && "$PWD" == /var/db/repos/nordpass-local ]] || exit 1
set -euo pipefail
cd /var/db/repos/nordpass-local
mkdir -p /etc/portage/repos.conf
printf '[nordpass-local]\nlocation = %s\nauto-sync = no\n' "$PWD" >/etc/portage/repos.conf/nordpass-local.conf
mkdir -p /etc/portage/package.license
echo "app-admin/nordpass-bin::nordpass-local all-rights-reserved" > /etc/portage/package.license/nordpass-ci
export USE="X"
export VIDEO_CARDS="virgl"
install -d -o portage -g portage -m 2775 /var/cache/distfiles
mkdir -p /etc/portage/package.use
printf "%s\n" "sys-fs/squashfs-tools lzma" "app-text/xmlto text" "media-libs/freetype harfbuzz" "app-crypt/gcr:0 gtk" "dev-python/pillow -truetype" > /etc/portage/package.use/nordpass-ci
emerge -1v sys-fs/squashfs-tools
for recipe in app-admin/nordpass-bin/*.ebuild; do
    pv=$(basename "$recipe" .ebuild)
    emerge -pv --with-bdeps=n "=app-admin/$pv::nordpass-local"
    ebuild "$PWD/$recipe" clean install
    image="$(portageq envvar PORTAGE_TMPDIR)/portage/app-admin/$pv/image"
    test -x "$image/usr/bin/nordpass"
    test -x "$image/opt/nordpass/nordpass"
    test -s "$image/usr/share/pixmaps/nordpass.png"
    grep -Fxq 'Exec=/usr/bin/nordpass %U' "$image/usr/share/applications/nordpass.desktop"
    python3 scripts/audit.py "$image/opt/nordpass"
done
