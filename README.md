# NordPass for Gentoo amd64

Unofficial overlay for the Linux NordPass desktop app on amd64 glibc. The vendor binary requires glibc, so musl profiles are unsupported. The initial release packages 7.14.7 (Snap revision 237). The repository contains packaging instructions only. Portage downloads the vendor Snap and verifies its Manifest hashes.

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

## Checks and versioned releases

[Overlay QA](https://github.com/neocorteqz/nordpass-gentoo/actions/workflows/qa.yml) runs on pull requests, pushes to main and manual dispatch. It runs pkgcheck, updater tests, a Portage dependency preview and the ebuild through its install phase in a disposable Gentoo stage3 container. This stages the client without merging it or opening a vault. [Security and review](SECURITY.md) describes the checks and their limits.

To reproduce from a clean checkout with Docker on amd64, first review the Dockerfile and scripts/build.sh. The script changes Portage settings inside the disposable container and must never run on the host.

```bash
docker build -f .github/Dockerfile -t nordpass-test .
docker run --rm nordpass-test
```

For each reviewed version, choose **Actions → Draft packaging release → Run workflow** on main. Enter the ebuild version such as `7.14.7` without the v prefix. The workflow repeats QA, checks the recipe at the tested commit and creates a draft tagged `v7.14.7`. Edit the notes to record the Snap revision, changed dependencies and desktop tests before publishing. Never attach the downloaded Snap. Portage sync follows the repository branch regardless of release tags.

## Troubleshooting

| Symptom | Check |
|---|---|
| Portage cannot see the package | Run `portageq get_repo_path / nordpass-local` and check the sync result. |
| XZ extraction fails | Verify `sys-fs/squashfs-tools[lzma]` is installed. |
| Browser authentication stops after verification | Check `xdg-mime query default x-scheme-handler/nordpass` returns `nordpass.desktop`. Quit any previous tray instance and retry from the application. Never paste a callback URL. |
| Old installation opens | Check the Exec line of user desktop entries and autostart files. The system launcher is /usr/bin/nordpass. |
| No packaged process visible | Open the vault window and run `bash scripts/verify.sh` from the checkout as the same user. A hidden process role is inconclusive. |
| QA flags an ELF change | Inspect the changed libraries before updating the reviewed baseline. Use `python3 scripts/audit.py /opt/nordpass --list` on a staged test installation. |

## Contributors

- [@neocorteqz](https://github.com/neocorteqz) maintains the overlay and tested installation, browser sign-in and vault access on Gentoo OpenRC.
- ChatGPT (OpenAI) assisted with the ebuild, update scripts, GitHub Actions workflows, documentation and troubleshooting.
