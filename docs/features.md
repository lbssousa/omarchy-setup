# Features

<!-- Generated from features.yml by `just docs`. Don't edit by hand. -->

What each automation does to a stock Omarchy 4.6, and whether it is on
until you choose otherwise with `just configure`. **Revert**: turning it
off undoes it on the next run; otherwise turning it off only stops
managing it. fish as every account's login shell isn't a feature: it is
always applied.

## Accounts and login

| Feature | Tag | Effect | Phases | Default | Revert |
|---|---|---|---|---|---|
| User accounts | `users` | adds the accounts in group_vars/all/users.yml (fish as login shell, wheel, omarchy-users or omarchy-child, subuid ranges) | system | off | no |
| omarchy-multiuser | `omarchy-multiuser` | adds forks of Omarchy's single-owner tools (a LUKS key per person that picks them at boot, a password-only greeter, per-user FIDO2/fingerprint, migrations, child accounts and blocked apps); modifies the greetd login screen (a password that finds the account, one automatic login for whoever unlocked the disk) and the initramfs | system, user | off | no |
| PAM order | `pam-auth-order` | modifies the sudo and polkit PAM stacks (fingerprint, then FIDO2/U2F, then password) | system | on | no |
| polkit authentication cache | `polkit` | modifies polkitd's ExpirationSeconds | system | on | no |
| Shared checkout | `shared-checkout` | adds /opt/omarchy-setup and omarchy-setup-user, so every user can run their own phase | system | off | no |

## Base

| Feature | Tag | Effect | Phases | Default | Revert |
|---|---|---|---|---|---|
| Flatpak + Flathub + Bazaar | `flatpak` | adds Flatpak, the Flathub remote, Bazaar and the installation's languages; required by every Flatpak app option | system, user | on | no |
| git identity | `git-identity` | modifies ~/.gitconfig (user.name, user.email from the untracked local.yml) | user | on | no |
| git identity by folder | `git-dir-identity` | asks in the terminal for an e-mail and folders; adds ~/.config/git/identities/<e-mail> (user.email, and user.signingkey from the GPG key with that e-mail) and an includeIf per folder to ~/.gitconfig, so repositories there commit and sign with it (`just git-dir-identity` runs it alone) | user | off | no |

## Shell and prompt

| Feature | Tag | Effect | Phases | Default | Revert |
|---|---|---|---|---|---|
| Starship extras | `starship` | modifies ~/.config/starship.toml (Nix dev shell badge, commits ahead of/behind) | user | on | no |
| Starship inside distrobox | `starship-distrobox` | modifies ~/.config/starship.toml and ~/.bashrc (container name in the prompt) | user | on | no |

## Desktop

| Feature | Tag | Effect | Phases | Default | Revert |
|---|---|---|---|---|---|
| File dialogs from the default file manager | `file-chooser` | modifies the FileChooser portal (the default file manager's picker, Flea's or Files'; Omarchy's for one without) and the Qt platform theme (qt6ct); adds qt5ct/qt6ct | system, user | on | yes |
| Column resize keys (scrolling layout) | `hypr-scrolling-resize` | adds SUPER+[ and SUPER+] to ~/.config/hypr/bindings.lua | user | on | yes |
| Vertical workspace switch animation | `hypr-vertical-workspaces` | modifies ~/.config/hypr/looknfeel.lua (switching workspaces scrolls vertically, slidevert, instead of snapping) | user | on | yes |
| Screen scale + text size | `text-size` | modifies the monitor scale (100%, the login screen's too), GDK_SCALE, the shell/terminal text size and the GNOME font sizes | system, user | on | no |
| Night light at sunset/sunrise | `nightlight-solar` | adds a timer that follows the real sunset/sunrise with hyprsunset | user | on | yes |
| Firefox follows the Omarchy theme | `omafox` | adds the Omafox add-on to Firefox's policies, its native messaging host and a theme-set hook; the add-on stays in the profile when reverted | system, user | on | yes |
| Caps Lock as Esc | `capslock` | modifies the keyboard options (Caps Lock = Esc, Shift+Caps Lock = Caps Lock, Compose on the Menu key instead of Shift+Caps Lock) | user | on | yes |
| Superwhisper hold-to-talk on the right Ctrl | `superwhisper-hold-key` | modifies Superwhisper's hold-to-talk key (RightAlt, which is AltGr on ABNT2 keyboards) to the right Ctrl | user | on | yes |

## Themes

| Feature | Tag | Effect | Phases | Default | Revert |
|---|---|---|---|---|---|
| Omadwaita themes | `omadwaita-themes` | adds three Adwaita-based Omarchy themes | user | on | no |
| Omaraptor themes | `omaraptor-themes` | adds three Omarchy themes on the GNOME palette with Bluefin wallpapers; modifies the Flatpak global override (GTK config read-only) | user | on | no |
| Omaraptor day/night switching | `omaraptor-theme-auto` | adds a timer switching the Omaraptor theme at sunrise/sunset | user | on | yes |
| Osaka Jade theme | `osaka-jade-theme` | adds the Osaka Jade theme (git, omacom/omarchy-osaka-jade-theme), over Omarchy's bundled copy | user | off | no |
| Piedmont Gold themes | `piedmont-gold-theme` | adds the Piedmont Gold and Piedmont Gold Light themes (git, wesleygrimes/omarchy-piedmont-gold-theme and -light-theme) | user | off | no |
| Bibata mouse cursor | `bibata-cursor` | adds the Bibata cursor themes (AUR bibata-cursor-theme-bin); modifies your mouse cursor to the one chosen in `just configure` (XCURSOR_THEME in ~/.config/environment.d, the GNOME cursor-theme setting, Hyprland's cursor). Turned off, Omarchy's cursor comes back; the package stays, for other accounts | system, user | off | yes |

## Omarchy shell plugins and prompts

| Feature | Tag | Effect | Phases | Default | Revert |
|---|---|---|---|---|---|
| Omarchy shell plugins | `plugins` | adds the shell plugins in omarchy_plugins (and their dependencies), and SHIFT+ALT+SPACE for the omacast launcher to ~/.config/hypr/bindings.lua | system, user | on | no |
| omapin (GnuPG prompt) | `pinentry` | adds omapin and makes it gpg-agent's pinentry | system, user | on | no |
| omaskpass (SSH prompt) | `ssh-askpass` | adds omaskpass and makes it the SSH key/FIDO2 prompt (SSH_ASKPASS); removes ssh-askpass-omarchy | system, user | on | no |
| polkit-omarchy | `polkit-agent` | modifies the polkit agent (replaces Omarchy's omarchy.polkit plugin) | system, user | on | no |
| xdg-desktop-portal-omarchy (clipboard portal) | `clipboard-portal` | adds the RemoteDesktop/Clipboard portals (clipboard only, after a shell dialog), so the Bitwarden Flatpak copies natively on Wayland; off, it runs under XWayland | system, user | on | no |
| fingerprint-omarchy (fingerprint panel) | `fingerprint` | replaces Omarchy's fingerprint panel (Setup › Security › Fingerprint) with a fork from the Omarchy plugin marketplace that registers the finger you choose (the first one through Omarchy's own setup, PAM included), tests your fingerprints and deletes them one by one with your own password; removes the fingerprint-omarchy package. Off, it removes the plugin and Omarchy's panel is back | system, user | on | yes |
| security-key-omarchy (security key overlay) | `security-key` | adds the security-key-omarchy package and an overlay from the Omarchy plugin marketplace to register your FIDO2 keys for sudo/polkit in /etc/fido2/fido2 and import their OpenPGP and SSH keys, opened from Setup › Security; adds pam_u2f to the sudo and polkit PAM stacks, asking for the PIN and a touch of the key (the overlay's switch can drop the PIN; later runs keep that choice) | system, user | on | no |
| openssh with askpass touch notifications | `openssh-askpass` | modifies the openssh package (rebuilt with a patch) | system | on | no |

## Development

| Feature | Tag | Effect | Phases | Default | Revert |
|---|---|---|---|---|---|
| gregorio-lsp | `gregorio-lsp` | adds clang, rustup and the Gregorio language server, grelint and grefmt | system, user | on | no |
| LazyVim extras | `lazyvim` | modifies LazyVim (LaTeX extra, gregorio.nvim) | user | on | no |
| Podman | `podman` | adds rootless Podman (alongside Omarchy's Docker) | system, user | on | no |
| Distrobox | `distrobox` | adds Distrobox | system, user | on | no |
| Nix | `nix` | adds Nix (multi-user, flakes) on its own btrfs subvolume, and nix-direnv | system, user | on | no |
| direnv | `direnv` | adds direnv, hooked into fish and bash | system, user | on | no |

## Portuguese (Brazil)

| Feature | Tag | Effect | Phases | Default | Revert |
|---|---|---|---|---|---|
| pt-BR language | `ptbr-locale` | modifies Omarchy's language (omarchy-language pt-BR) and /etc/locale.conf | system, user | on | no |
| Folders in Portuguese | `ptbr-xdg-user-dirs` | modifies the personal folders (Documents → Documentos, Pictures → Imagens, ...) | user | on | no |
| Browsers in Portuguese | `ptbr-browsers` | modifies Firefox's RequestedLocale and the Chromium family's page language | system, user | on | no |
| man pages in Portuguese | `ptbr-man-pages` | adds man-pages-pt_br | system | on | no |
| OCR in Portuguese | `ptbr-ocr` | adds tesseract-data-por; modifies OMARCHY_OCR_LANGS | system, user | on | no |

## Hardware

| Feature | Tag | Effect | Phases | Default | Revert |
|---|---|---|---|---|---|
| Goodix 538d fingerprint reader | `libfprint` | modifies libfprint (goodix538d fork); adds a desync watchdog and a pacman hook that pins the fork | system | on | no |
| No display connector polling (the BIOS-logo flash at login) | `drm-poll` | adds the kernel parameter drm_kms_helper.poll=0 (group 99-drm-poll, boot images rebuilt); stops i915's connector poll from showing the firmware picture between the boot splash and the desktop on some boots | system | off | yes |
| EPSON L4160 printer | `printer` | adds the driverless L4160 queue as the default printer | system, user | on | no |

## Boot and security (opt-in)

| Feature | Tag | Effect | Phases | Default | Revert |
|---|---|---|---|---|---|
| Boot loader (Limine or systemd-boot) | `bootloader` | modifies the boot loader to the one chosen in `just configure` - systemd-boot through Omarchy's omarchy-boot-switch (a trial boot, then Limine removed at the second reboot); choosing Limine again reverts a switch that hasn't finished | system | off | no |
| Secure Boot (sbctl) | `secureboot` | adds sbctl keys; signs for the boot loader the bootloader feature chose (or Omarchy's, without it) - modifies Limine (checksums, hash_mismatch_panic) or signs systemd-boot and has omarchy-boot-sync sign the boot images (signing=required) | system | off | no |
| Yubikey GPG key | `gpg-yubikey` | adds pcscd (scdaemon through it), the card's public key (ultimate trust) and git commit signing | system, user | off | no |
| Security key wizard (FIDO2, OpenPGP, SSH) | `security-key-wizard` | asks in the terminal what to do with the key plugged in, with the security-key-omarchy overlay's options - registers it and a backup key for sudo/polkit and sets whether they ask for its PIN; imports and trusts its OpenPGP key, signs git commits with it; imports or makes resident SSH keys and sets up their git hosts (`just security-key` runs it alone) | user | off | no |

## Extras (opt-in)

| Feature | Tag | Effect | Phases | Default | Revert |
|---|---|---|---|---|---|
| Homebrew | `homebrew` | adds Homebrew for Linux (/home/linuxbrew) and bbrew | system, user | off | no |
| BGRT boot theme | `bgrt-theme` | adds an Omarchy theme from the firmware logo, and puts that logo on Omarchy's boot splash and omarchy-multiuser's login screen, on black with a white password field whatever theme anyone picked | system, user | off | no |
| Google Drive (rclone) | `rclone-gdrive` | adds rclone mounts of Google Drive (systemd --user) | system, user | off | no |

## Apps

Each category lists its installation alternatives; several can be
installed side by side. Options are declarative: one left out is
uninstalled, Omarchy's own (**stock**) included, unless it is marked
as kept. **Omarchy's own** apps are the exception: Omarchy installs and
removes them as its releases change, never this repository, and they
can be the default app wherever they are installed. ★ marks what is
installed by default, and the default app where the category has one.

### Web browsers

Default app: default browser (omarchy-default-browser); the menu also asks whether to keep Omarchy's native web apps or rebuild them with an installed browser.

| Option | Source | Notes |
|---|---|---|
| Google Chrome ★ (default) | pacman `google-chrome` | stock |
| Firefox | pacman `firefox` |  |
| Firefox | flatpak `org.mozilla.firefox` |  |
| Brave Origin | aur `brave-origin-bin` |  |
| Brave | flatpak `com.brave.Browser` | Omarchy's web apps stay as they are: PWA install through machine policy is unverified inside its sandbox |

### Password managers

Default app: default password manager (SUPER+SHIFT+SLASH, autostart, SSH agent).

| Option | Source | Notes |
|---|---|---|
| Bitwarden ★ (default) | flatpak `com.bitwarden.desktop` | copies passwords through the clipboard portal (clipboard-portal feature); without that feature it runs under XWayland |
| Bitwarden | pacman `bitwarden` |  |
| KeePassXC | flatpak `org.keepassxc.KeePassXC` |  |
| KeePassXC | pacman `keepassxc` | 2.8.0 or later |

### Office suites

| Option | Source | Notes |
|---|---|---|
| LibreOffice | pacman `libreoffice-fresh` | stock |
| LibreOffice | flatpak `org.libreoffice.LibreOffice` |  |
| ONLYOFFICE ★ | flatpak `org.onlyoffice.desktopeditors` |  |
| ONLYOFFICE | aur `onlyoffice-bin` |  |
| ArtCraft: WordCraft, GridCraft, DeckCraft | bundle `artcraft-launcher` | early alpha; the apps are picked in the ArtCraft Launcher, which installs them as host Flatpaks (its sandbox may talk to org.freedesktop.Flatpak) |

### Graphics

| Option | Source | Notes |
|---|---|---|
| Pinta | pacman `pinta` | stock |
| Pinta ★ | flatpak `com.github.PintaProject.Pinta` |  |
| Inkscape (+ svg2tikz) ★ | pacman `inkscape` |  |
| Inkscape | flatpak `org.inkscape.Inkscape` |  |
| GIMP | pacman `gimp` |  |
| GIMP | flatpak `org.gimp.GIMP` |  |
| Krita | pacman `krita` |  |
| Krita | flatpak `org.kde.krita` |  |
| ArtCraft: PhotoCraft, VectorCraft, LightCraft, DesignCraft, FigCraft | bundle `artcraft-launcher` | early alpha; the apps are picked in the ArtCraft Launcher, which installs them as host Flatpaks (its sandbox may talk to org.freedesktop.Flatpak) |

### Document viewers (PDF)

Default app: default PDF viewer.

| Option | Source | Notes |
|---|---|---|
| Papers ★ | pacman `papers` | stock |
| Zathura ★ (default) | flatpak `org.pwmt.zathura` |  |
| Zathura | pacman `zathura`, `zathura-pdf-mupdf` |  |

### Torrent clients

Default app: default handler for magnet links (x-scheme-handler/magnet).

| Option | Source | Notes |
|---|---|---|
| qBittorrent ★ (default) | flatpak `org.qbittorrent.qBittorrent` |  |
| qBittorrent | pacman `qbittorrent` |  |

### Chat and video calls

| Option | Source | Notes |
|---|---|---|
| Discord ★ | pacman `discord` | replaces Omarchy's Discord web app; SUPER+SHIFT+D opens it |
| Discord | flatpak `com.discordapp.Discord` | replaces Omarchy's Discord web app; SUPER+SHIFT+D opens it |
| Zoom ★ | aur `zoom` | replaces Omarchy's Zoom web app; SUPER+SHIFT+Z opens it |
| Zoom | flatpak `us.zoom.Zoom` | replaces Omarchy's Zoom web app; SUPER+SHIFT+Z opens it |

### Video

| Option | Source | Notes |
|---|---|---|
| ArtCraft: FilmCraft, EffectCraft | bundle `artcraft-launcher` | early alpha; the apps are picked in the ArtCraft Launcher, which installs them as host Flatpaks (its sandbox may talk to org.freedesktop.Flatpak) |

### Editors

| Option | Source | Notes |
|---|---|---|
| Emacs (AUCTeX ★ | pacman `omarchy-emacs`, `emacs-wayland` |  |
| Zed (Omazed theme) ★ | pacman `zed`, `omazed` |  |

### Terminal workspaces

| Option | Source | Notes |
|---|---|---|
| Herdr desktop app ★ | pacman `herdr-app` | pulls in herdr-core (the hc server); Omarchy's Herdr TUI (SUPER+CTRL+RETURN) stays as it is |

### File managers

Default app: default file manager (inode/directory).

| Option | Source | Notes |
|---|---|---|
| Files (Folio) | pacman `folio` | Omarchy's own; Omarchy's file manager; Super+Shift+F opens it, and it is Omarchy's Open/Save dialog |
| Flea ★ (default) | pacman `flea` |  |

## Mouse cursor

The cursor themes the `bibata-cursor` feature offers (AUR `bibata-cursor-theme-bin`);
`just configure` asks which one when the feature is on. ★ marks the default.

| Theme | Look |
|---|---|
| `Bibata-Modern-Classic` ★ | black · rounded |
| `Bibata-Modern-Ice` | white · rounded |
| `Bibata-Modern-Amber` | amber · rounded |
| `Bibata-Original-Classic` | black · sharp |
| `Bibata-Original-Ice` | white · sharp |
| `Bibata-Original-Amber` | amber · sharp |
| `Bibata-Modern-Classic-Right` | black · rounded · pointing right (left-handed) |
| `Bibata-Modern-Ice-Right` | white · rounded · pointing right (left-handed) |
| `Bibata-Modern-Amber-Right` | amber · rounded · pointing right (left-handed) |
| `Bibata-Original-Classic-Right` | black · sharp · pointing right (left-handed) |
| `Bibata-Original-Ice-Right` | white · sharp · pointing right (left-handed) |
| `Bibata-Original-Amber-Right` | amber · sharp · pointing right (left-handed) |

## Boot loader

The boot loaders the `bootloader` feature offers; `just configure` asks
which one when the feature is on, and `secureboot` signs for it. ★ marks
the default. systemd-boot moves the machine there with `omarchy-boot-switch`
(see docs/secureboot.md).

| Loader | Notes |
|---|---|
| `limine` ★ | Omarchy's loader (checksummed limine.conf) |
| `systemd-boot` | signed boot images (omarchy-boot-switch, two reboots) |
