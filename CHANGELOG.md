# Changelog

## Unreleased

- **The solar night light no longer needs uwsm.** `nightlight-solar-sync`
  restarts hyprsunset with `systemd-run` instead of `uwsm app -t service`:
  uwsm left Omarchy after 4.6.1 (omacom/omarchy#22226), so a fresh install
  has none. It also waits for the old hyprsunset to exit first. Otherwise
  Hyprland can refuse the new one ("A CTM manager is already running"), which
  happened in 3 of 5 runs in a 4.6.1 VM.
- **omarchy-multiuser v0.22.1** (was v0.19.2): coming back to your own
  desktop through greetd's login screen (after *Switch user*) asks for the
  password once. Root unlocks it from the login screen's PAM stack, only
  after the right password and never for the automatic login (v0.20.0).
  Resynced with Omarchy's `quattro`; its *Setup › Security › TPM* is an
  administrators' entry and refuses TPM2 disk unlock with more than one
  person, since turning it on replaces everyone's disk key (v0.21.0).
  *System › Switch User* goes straight to the login screen (v0.22.0). The
  login screen reads `greeter.d/hyprland.lua` again, so its scale is
  pinned to `omarchy_greeter_monitor_scale` (100%) instead of Hyprland's
  DPI-based one: `/etc/omarchy-multiuser` was root's alone (v0.22.1).

- **The Goodix 538d libfprint survives Omarchy's fingerprint setup.** The
  fork is now packaged as `libfprint-goodix538d` (was `libfprint-git`,
  epoch 2): `omarchy-setup-security-fingerprint` reinstalls the omarchy
  repo's `libfprint-git`, which has no driver for the reader, whenever
  `libfprint-2.so.2` belongs to a package of that name, whatever its version.
  `just apply libfprint` replaces the old package. The pre-refresh-pacman
  hook that pinned `libfprint-git` through a channel switch is removed: no
  repository has a package by the new name.
- **omaskpass v0.6.1** (was v0.5.0): every dialog has the polkit agent's
  anatomy, with a translated title pill over a one-row card. Git's HTTPS
  username prompt gets a plain text field instead of a password field, and
  secret fields say what they want (Enter password, Enter passphrase)
  instead of "Enter response".
- **omapin v0.6.0** (was v0.4.3): every dialog has the polkit agent's
  anatomy, as in omaskpass: gpg-agent's description goes in the title pill
  over a one-row card, with its error in red. Enter no longer confirms a
  confirmation by itself, an eye in the field shows what's typed, and the
  save option reads "Save in keyring" in the shell's language. The dialog
  can save a key's passphrase in the keyring, off until turned on in the
  prompt. Passphrases `pinentry-gnome3` saved there are now used without a
  prompt; `no-allow-external-cache` in `~/.gnupg/gpg-agent.conf` turns both
  off.
- **polkit-omarchy v0.6.0** (was v0.5.0): with a security key that asks for a
  PIN, a second attempt after a wrong password shows the key instead of
  staying on "Checking...". While waiting for the touch, the dialog shows
  just a key icon, as in omacom/omarchy#16094; a custom `cue_prompt` is no
  longer read.
- **WhatsApp is a real PWA again.** The `pwa_install_url` of the previous
  fix (`https://web.whatsapp.com/login/`) is gone: signed in, that page is a
  hand-off without a manifest, which left an app scoped to `/login/` that
  opened in a minimal-ui window. The policy installs from
  `https://web.whatsapp.com` again; the profile must be signed in to
  WhatsApp Web for Chrome to read its manifest.
- **Each PWA shows once in the launcher.** The PWA policy reaches every
  Chrome profile; the other profiles' shortcuts for the same web apps are now
  hidden (`NoDisplay=true`).
- **WhatsApp and Google Messages replace Omarchy's launchers too.** Their
  PWAs were installed but never recognized, so Omarchy's launchers stayed
  beside Chrome's shortcuts: Messages' manifest is named just `Messages`
  (now its `manifest_hint`), and a shortcut still named after the site's bare
  host name (`web.whatsapp.com`) is now accepted.
- **The Bitwarden Flatpak's menu bar follows the dark theme.** The flatpak
  play installs `org.gtk.Gtk3theme.Adwaita-dark`: GTK 3 in the sandbox got
  `Adwaita-dark` from the portal but had no such theme, so it fell back to
  light Adwaita under Bitwarden's dark UI.
- **Bitwarden's SSH agent survives Omarchy's TPM SSH agent.** With Bitwarden
  as the default password manager, `ssh-tpm-agent.socket` is masked: the
  next Omarchy release's migration (omacom/omarchy#22435) would otherwise
  make the TPM agent the SSH agent, since gcr's is masked here, and its
  `environment.d/95-ssh-tpm-agent.conf` would override Bitwarden's
  `SSH_AUTH_SOCK`. Switching away from Bitwarden unmasks it.
- **Bitwarden's SSH agent keeps SSH_AUTH_SOCK after a logout.** The play
  that masks gcr-ssh-agent now also stops it and re-exports the variable:
  masking left a running socket's `SSH_AUTH_SOCK` in the session, which uwsm
  put back at logout, so the next login pointed at gcr instead of Bitwarden.
- **omarchy-multiuser v0.19.2** (was v0.19.0): resynced with Omarchy
  4.6.0-rc4, where *Setup > Security > Secure Boot* is an administrators'
  entry (v0.19.1); the lock screen answers each password prompt once, so a
  wrong password is no longer replayed into the next prompt (v0.19.2).
- **abutre's web apps are Google Chrome PWAs again** (`pwa: true`), their
  launchers under the icons of Omarchy's icon sets (new `icon` in each
  `webapps` entry). The policy still reaches every Chrome profile: it is meant
  for the personal one alone. A PWA whose id is remembered but which Chrome
  has uninstalled is now waited for, so Chrome's own shortcut doesn't stay
  beside the launcher.
- **omarchy-multiuser v0.19.0** (was v0.18.3): the maker's logo no longer
  shows between the login screen and the desktop.
- **The `secureboot` feature is gone**, with its playbook (Secure Boot with
  your own sbctl keys) and walkthroughs: Secure Boot is Omarchy's own
  (`omarchy-boot-secure`). `just apply secureboot` no longer exists.
- **omarchy-multiuser v0.18.3** (was v0.18.2): the greetd login screen can
  read `/etc/omarchy-multiuser/greeter.d/` again, so the scale pinned by
  `text-size` takes effect.
- **Agents plugin resynced with Omarchy 4.6.0-rc3** (agents-omarchy
  `ce4b368`, was `7132953`): the bar icon alerts only on the plan's own
  quota, the delete button is redrawn and reachable by keyboard,
  notifications show the agent's logo, local model offers use `ram_gib` and
  both Thinking Machines marks are new. The pace marker stays.
- **omarchy-multiuser v0.18.2** (was v0.18.1): resynced with Omarchy
  4.6.0-rc3; opening the laptop lid lights the lock screen of the session on
  screen, and *Update > Secure Bootloader* is an administrators' entry.
- **abutre's web apps are Omarchy's own again** (`pwa: false`): the PWA policy
  is machine-wide, so every Chrome profile got the apps and each showed up
  twice in the launcher. Microsoft Teams, which Omarchy doesn't ship, is made
  by hand.
- **`drm-poll` feature** (off by default, `just configure` > Hardware): adds
  `drm_kms_helper.poll=0` to the kernel command line (`omarchy-boot-cmdline`,
  boot images rebuilt). Stops the screen flashing back to the firmware (BIOS)
  logo between Omarchy's boot splash and the desktop on some boots: i915's
  periodic connector poll raised a hotplug event while the splash had let go of
  DRM master. Turned off, it is removed.
- **`bgrt-theme` leaves the greetd splash and login screen to Omarchy**: the
  firmware logo, its black colours and the initcpio hook that put them in the
  boot image are removed (boot images rebuilt). Only the desktop theme remains.
  Reason: with Omarchy's own look the screen visibly flashes back to the
  firmware picture between the splash and the desktop on some boots (fixed by
  the `drm-poll` feature).
- **omarchy-multiuser v0.18.1** (was v0.17.0): the login screen's Hyprland
  runs an administrator's `greeter.d/hyprland.lua`.
- **Login screen scale under greetd** (`text-size`): pinned again, through
  that `hyprland.lua` (omarchy-multiuser 0.18.0 on); the SDDM files are
  removed.
- `bgrt-theme` no longer carries the Plymouth and SDDM themes of Omarchy
  4.5; it removes their leftovers, theme directories included.
- omarchy-multiuser's SDDM watchers (`omarchy-mu-sddm-guard.path`,
  `omarchy-mu-sddm-sync.path`), which do nothing under greetd, are turned
  off.
- Removed `playbooks/system/sddm.yml`: Omarchy 4.6 logs in with greetd, and
  omarchy-multiuser starts it with its own configuration. The play only
  checked for the multi-user SDDM theme and ran `omarchy-mu-sddm-guard` to
  drop SDDM's `autologin.conf`, which greetd doesn't read.

- **fingerprint-omarchy 1.0.0** (was 0.3.0): a fork of Omarchy 4.6's
  fingerprint panel that takes its place, so Setup › Security › Fingerprint
  and the first-run invitation open it with no menu override (the one earlier
  runs wrote is dropped). It registers the finger you choose among all ten,
  tests your prints and deletes them one by one; the first registration runs
  Omarchy's own setup, PAM included. Turning the feature off now removes the
  plugin and gives the panel back to Omarchy.

- **BGRT boot theme: black login screen, white password field.** Under
  greetd, Omarchy's boot splash and login screen take their colours from
  whichever theme an administrator last switched to, so the firmware logo sat
  on that theme's background and the password field took its foreground. The
  playbook now also replaces their `SplashColors.qml` (in the boot image and
  in omarchy-multiuser's greeter.d) with fixed colours, as the Plymouth and
  SDDM themes had: black background, white field, lock, eye and dots, red
  after a wrong password (`bgrt_splash_colors`).

- Fixed: every run after the first failed in the user phase at fzf.fish
  (`'NoneType' object has no attribute 'startswith'`). ansible-core 2.22's
  git module looks for `refs/remotes/origin/HEAD` when updating a shallow
  checkout (`depth: 1`) of a tag, and a shallow tag clone has none. The
  fzf.fish, extra theme and Arch openssh checkouts are now full clones.

- **Releases for Omarchy 4.6.0-rc2**: omarchy-multiuser v0.17.0 (greetd
  login and switch user, greeter overrides for the BGRT logo; needs
  omarchy >= 4.6.0rc2), polkit-omarchy v0.5.0 (rc2's Cancel pill and
  fingerprint setup label) and agents-omarchy at 7132953 (rc2's built-in;
  Gemini's weekly limit now comes from Omarchy's own collector through agy,
  so the AICode workaround is gone).

- **BGRT boot theme under greetd** (Omarchy after 4.6): Omarchy's own boot
  splash and login screen replace Plymouth and SDDM, and take only colours
  from the theme. The playbook now builds a `Logo.qml` for this machine that
  draws the firmware logo exactly where the firmware did (its x and y offset,
  in the display's pixels at any scale), with the small Omarchy wordmark under
  the password field: an initcpio hook (`omarchy-setup-bgrt-splash`, appended
  after `omarchy-splash` by a mkinitcpio.conf.d drop-in) puts it in the boot
  image, and omarchy-multiuser's login screen takes it from
  `/etc/omarchy-multiuser/greeter.d` (needs the omarchy-multiuser release
  with greeter overrides). Under greetd the SDDM selection and the Plymouth
  restore hook are removed and Plymouth, which only draws the shutdown screen
  now, gets Omarchy's theme back. Omarchy's own login screen and the shell's
  startup cover keep Omarchy's wordmark. Before greetd, nothing changes.

- **Chat and video calls** (apps: communication): native Discord (pacman or
  Flathub) and Zoom (AUR or Flathub) in place of Omarchy's web apps. While
  one is installed, Omarchy's launcher goes and SUPER+SHIFT+D / SUPER+SHIFT+Z
  open it or focus its window; uninstalled, Omarchy's launcher comes back.
- **Removing Omarchy's web apps**: `webapps_omarchy_removed` in
  users/<name>.yml lists web apps to drop whatever the engine, with the
  keybinds to unbind (abutre: Basecamp, HEY, X). The X PWA is gone from
  abutre's list.
- The PWA swap now finds a browser shortcut named after the url with a
  trailing slash (Chrome names Google Photos' `https://photos.google.com/`).
- **PWAs open in their own window**: the YouTube PWA opened in a browser tab,
  because its app id is the one Chrome preinstalls in "open in a tab" mode,
  which beats the policy's `default_launch_container: window`. `just user`
  now reads each PWA's display mode from the profile's web apps database and
  switches any in a tab to its own window (the same as chrome://apps › Open
  as window). That needs the browser closed: with a terminal the run asks to
  close it, otherwise it warns. Installs python-plyvel.

## 0.2.0 (2026-11-27)

- **Ready for Omarchy 4.6.0rc1.**
  - polkit-omarchy 0.4.0 (was 0.3.0): 4.6 asks for encrypted drives'
    passwords through the polkit agent (`omarchy.polkit unlockDrive`), which
    0.3.0 lacks, so with it no encrypted drive unlocked. Its prompts also
    follow 4.6's agent.
  - omarchy-multiuser 0.15.0 (was 0.14.2): on 4.6, Update > Password stays
    per person, and Factory Reset, Hostname and Snapshots are for
    administrators.
  - The bar's screensaver guard steps aside on 4.6, whose screensaver is
    drawn natively and is no longer a window: the watcher isn't installed
    there, and one already installed is removed.
  - The fish port follows Omarchy 4.6.0rc1's bash files: the `ca` alias
    (Antigravity), `eff` passing further arguments to the editor, `tsl` and
    `hsl` checking the pane count and taking the command as several
    arguments, herdr panes picking up the desktop's `WAYLAND_DISPLAY`, and
    the agent account dispatchers kept first in PATH after mise changes it.
    On Omarchy 4.5 the fish play now warns that the bash files differ from
    the ones it follows; nothing breaks.
  - `tdlm` no longer trips on an argument starting with `-`, which fish's
    `string join` took for one of its own options.

## 0.1.0 (2026-11-27)

The first release: Ansible automation that sets up a freshly installed
Omarchy 4.5 desktop, with a menu to choose what to apply, for one person or
several sharing the machine.

- **Two phases.** `just system` (packages, /etc, PAM, the login screen,
  signed plugin builds; administrators only, one polkit authentication up
  front under `run0 --empower`) and `just user` (each person's ~/.config,
  session services and shell plugins, run as themselves). `just setup` runs
  both; `just apply <id>...` runs only the features named.
- **`just configure`**, a gum menu over the feature catalog (`features.yml`,
  documented in `docs/features.md`): the features to apply, the apps per
  category with their installation alternatives (native, AUR, Flathub or a
  release bundle) and default app, the web apps engine (Omarchy's native web
  apps, Firefox Taskbar Tabs, or Chrome/Chromium/Brave PWAs), and the Bibata
  mouse cursor theme. Choices go to `~/.config/omarchy-setup/features.yml`;
  features marked to revert are undone when turned off.
- **Accounts and login**: the accounts in `group_vars/all/users.yml` (fish as
  login shell, administrators, child accounts, subuid ranges; `just users`),
  [omarchy-multiuser](https://github.com/lbssousa/omarchy-multiuser) for
  several people on one machine, the PAM order, and a shared checkout every
  user runs their own phase from (`just publish`, `omarchy-setup-user`).
- **Desktop**: file dialogs from the default file manager, column resize keys
  and vertical workspace animation for Hyprland, screen scale and text size,
  night light at sunset and sunrise, the bar hidden under the screensaver,
  Firefox following the Omarchy theme, Caps Lock as Esc, Superwhisper
  hold-to-talk.
- **Themes**: Omadwaita, Omaraptor (with day/night switching), Osaka Jade and
  Piedmont Gold, and the Bibata mouse cursor.
- **Omarchy shell plugins**: the Agents panel, Dropbox, fingerprint and
  security key overlays, polkit agent, askpass and pinentry dialogs, and
  more, built and signed in the system phase.
- **Shell and development**: fish with ports of Omarchy's bash functions,
  Starship extras, LazyVim extras, Podman, Distrobox, Nix, Homebrew.
- **Portuguese (Brazil)**: folders, browsers and OCR in Portuguese.
- **Hardware and security**: the Goodix 538d fingerprint reader, the EPSON
  L4160 printer, Secure Boot with sbctl, a Yubikey GPG key, and the security
  key wizard (`just security-key`: FIDO2, OpenPGP, resident SSH keys), plus
  `just git-dir-identity` for a git identity per folder.
- **Extras**: the BGRT boot theme and Google Drive through rclone.
- **Checks**: `just check` syntax-checks every entry point, keeps the two
  phases apart (no root in the user phase, no user session in the system
  phase), matches the catalog against the plays' tags and keeps
  `docs/features.md` current; CI runs it on every pull request and push to
  main.
