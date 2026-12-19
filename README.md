# NordPass for Gentoo amd64

Unofficial overlay for the Linux NordPass desktop app. The initial release packages 7.14.7 (Snap revision 237). The repository contains packaging instructions only. Portage downloads the vendor Snap and verifies its Manifest hashes.

The launcher uses Wayland in Wayland sessions and X11 otherwise. The initial install and vault unlock were tested on Gentoo OpenRC with KDE Plasma Wayland. Other desktops are untested. Keep a working Secret Service provider and user namespaces available.

## Trust and limitations

Review this repository before enabling it. Ebuilds run during privileged package installation. This repack bypasses Snap's launcher and confinement and omits its sandbox-disabling flag. It has no Snap auto-refresh. The updater compares the store's SHA3-384 and size over HTTPS, without independently checking signed Snap assertions. Review NordPass terms before accepting the package license. Do not redistribute the binary.

## Install

Use the Git clone URL below. For a private remote, configure read access for the Portage sync user first. Never embed a token in a URL. If you already have a local overlay, follow the migration section first.

```bash
sudo emerge -av app-eselect/eselect-repository dev-vcs/git
sudo eselect repository add nordpass-local git https://github.com/neocorteqz/nordpass-gentoo.git
sudo emaint sync -r nordpass-local
sudo emerge -pv app-admin/nordpass-bin::nordpass-local
```

If you accept the terms, add this line once to your package.license configuration.

```text
app-admin/nordpass-bin::nordpass-local all-rights-reserved
```

```bash
sudo emerge -av app-admin/nordpass-bin::nordpass-local
xdg-mime default nordpass.desktop x-scheme-handler/nordpass
nordpass
```

An old user desktop entry can override the packaged one. Back it up outside the applications directory before testing. Quit any previous tray instance. Run `bash scripts/verify.sh` from the checkout. Filter mode 2 indicates seccomp filtering on that process. Process roles may be hidden. Neither filtering nor a running Secret Service proves comprehensive isolation or correct credential storage.

## Migrate an existing nordpass-local overlay

Wait until the remote is populated and accessible. Compare a fresh clone to your local files. Keep the same repository name for the world entry. For the original kit paths, back up both items before the install steps above. Stop if either backup exists.

```bash
sudo mv -n /etc/portage/repos.conf/nordpass-local.conf /root/nordpass-local.conf.original
sudo mv -n /var/db/repos/nordpass-local /var/db/repos/nordpass-local.original
```

Confirm both original paths are free. If sync fails, move the new checkout aside and remove only the new repository registration before restoring both backups to their original paths. The installed app stays in place.

## Maintain

Enable GitHub Actions and Issues to receive one review issue per newer revision. Run the workflow manually once after publishing. In a separate clean, user-owned checkout with Python 3 and curl, run:

```bash
python3 scripts/update.py
python3 scripts/update.py --prepare
git status --short
git diff
```

Review the untracked ebuild too. Inspect the new Snap metadata and payload for changed dependencies, flags and paths. Test the merge on a staging Gentoo system, launch, callback, lock, unlock and renderer checks before committing the new ebuild and Manifest. Same-version repacks require a manual Gentoo revision bump. No automatic commits or installations occur.

After publishing a reviewed update, sync the overlay and preview the upgrade.

```bash
sudo emaint sync -r nordpass-local
sudo emerge -pvu app-admin/nordpass-bin
```

To remove the client use `sudo emerge -av --unmerge app-admin/nordpass-bin`. User profiles remain. Never post vault data, tokens or callback URLs in issues.
