EAPI=8
inherit xdg
DESCRIPTION="NordPass desktop client from the upstream Linux Snap (unofficial repack)"
HOMEPAGE="https://nordpass.com/download/linux/"
SRC_URI="https://api.snapcraft.io/api/v1/snaps/download/00CQ2MvSr0Ex7zwdGhCYTa0ZLMw3H6hf_237.snap -> nordpass-237.snap"
S="${WORKDIR}/client"
LICENSE="all-rights-reserved"
SLOT="0"
KEYWORDS="amd64"
RESTRICT="mirror bindist strip test"
BDEPEND="sys-fs/squashfs-tools[lzma]"
RDEPEND="
 app-crypt/libsecret dev-libs/glib:2 dev-libs/nspr dev-libs/nss dev-libs/expat
 media-libs/alsa-lib media-libs/mesa net-print/cups
 sys-apps/dbus sys-libs/glibc virtual/libudev
 app-accessibility/at-spi2-core x11-libs/cairo x11-libs/gtk+:3
 x11-libs/libX11 x11-libs/libXcomposite x11-libs/libXdamage
 x11-libs/libXext x11-libs/libXfixes x11-libs/libXrandr
 x11-libs/libxcb x11-libs/libxkbcommon x11-libs/pango x11-misc/xdg-utils
"
src_unpack() {
 unsquashfs -no-progress -d "${S}" "${DISTDIR}/nordpass-237.snap" || die
}
src_install() {
 insinto /opt/nordpass
 doins -r locales resources
 doins *.pak *.bin *.dat *.so libvulkan.so.1 vk_swiftshader_icd.json
 exeinto /opt/nordpass
 doexe nordpass chrome_crashpad_handler
 dobin "${FILESDIR}/nordpass"
 insinto /usr/share/applications
 doins "${FILESDIR}/nordpass.desktop"
 insinto /usr/share/pixmaps
 newins meta/gui/icon.png nordpass.png
}
