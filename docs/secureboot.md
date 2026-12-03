# `just apply secureboot` — Secure Boot (sbctl, Limine or systemd-boot)

Usage guide for `playbooks/system/secureboot.yml`. Unlike the rest of this
repo, **this playbook is not part of `just setup`** — it touches
firmware/boot, so it only runs when called explicitly:
`just apply secureboot` (or `./run-empowered.sh ansible-playbook
playbooks/system/secureboot.yml`).

## Omarchy's own Secure Boot

Omarchy 4.6.0rc3 added an opt-in Secure Boot with a loader and kernel Omarchy
signs (`omarchy-boot-secure`). This playbook ends without signing once it is
enabled, and refuses to run while a package owns
`systemd-bootx64.efi.signed`. Moving a machine from this playbook's keys to it,
and what that trades away: [secureboot-omarchy.md](secureboot-omarchy.md).

## Prerequisites

- **Limine** with `limine-mkinitcpio-hook` (`limine-entry-tool`) — the
  default on Omarchy — or **Omarchy's systemd-boot**, once a machine has
  moved to it with `omarchy-boot-switch` (see
  [systemd-boot](#systemd-boot) below). The playbook fails early, without
  changing anything, on another bootloader (GRUB, a systemd-boot Omarchy
  doesn't manage).
- Physical access to enter the BIOS/UEFI twice during the process — not
  doable remotely over SSH.
- `run0` with interactive authentication (fingerprint or password).

## How it works

Limine has no shim or MOK/MOKmanager — the firmware verifies the
Limine binary's PE signature directly, and the kernel/initramfs are
protected by a BLAKE2b checksum embedded in that same binary
(`limine enroll-config`), not individual signatures. Once `sbctl` has
keys, any limine-entry-tool operation (including the pacman kernel
update hook) already re-signs the Limine binary on its own — this
playbook relies on that instead of a manual sign-and-enroll process.

## systemd-boot

Omarchy is moving x86 installs from Limine to systemd-boot
([omacom/omarchy#19667](https://github.com/omacom/omarchy/pull/19667), not
released yet): Secure Boot on stock hardware needs a Microsoft-signed shim,
which only chains to GRUB or systemd-boot. `omarchy-boot-switch` makes the
move in stages, offered during `omarchy update`, and `omarchy-boot-backend
--managed` says which loaders Omarchy keeps boot images for — the playbook
asks it, and signs for each (both while a switch is on trial; just Limine on
an Omarchy without it).

On systemd-boot every kernel build is a Unified Kernel Image (kernel,
initramfs and command line, one profile per snapshot), built by
`omarchy-boot-sync` with `ukify`, which signs it with `systemd-sbsign` when
the boot store (`/var/lib/omarchy/boot`) says `signing=required` and has
`keys/db.key` and `keys/db.crt`. Instead of the Limine steps, the playbook:

1. Links sbctl's db key into the store (`keys/db.key` →
   `/var/lib/sbctl/keys/db/db.key`, `keys/db.crt` → `db.pem`), so the images
   are signed with the key you enroll.
2. Sets `signing=required` in the store's `state`: from then on a missing key
   or a failed signature keeps the published images instead of publishing
   unsigned ones.
3. Signs systemd-boot with `sbctl sign -s` — the copy on the ESP
   (`EFI/systemd/systemd-bootx64.efi`), the fallback `EFI/BOOT/BOOTX64.EFI`
   once it is systemd-boot's, and `systemd-bootx64.efi.signed` next to
   systemd's own, which `bootctl update` installs. `-s` keeps them in sbctl's
   database, so its pacman hook signs them again after updates.
4. Runs `omarchy-boot-sync sync` to rebuild and publish the images signed,
   and shows `omarchy-boot-sync verify`.

### Choosing the loader

The loader is a choice of its own, above Secure Boot: the `bootloader`
feature (`playbooks/system/bootloader.yml`), where `just configure` asks for
Limine or systemd-boot. It runs before this playbook, which signs for the
loader it leaves the machine on:

- **systemd-boot**: needs `omarchy-boot-systemd` in Omarchy's repository,
  which replaces Limine's packages at the end of the switch. Omarchy
  4.6.0rc1 ships `omarchy-boot-switch` but not that package (in no channel,
  as of 2026-11-27), so the play warns and leaves the machine on Limine,
  before touching anything; the first run after an `omarchy update` that
  brings it makes the switch.
  Then `omarchy-boot-switch --check`, and `--apply`, which
  stages systemd-boot next to Limine for a trial boot (BootNext). Reboot once
  for the trial (one that fails comes back up on Limine), once more to finish
  the switch, which removes Limine. Run with this playbook in the same pass
  (`just apply bootloader secureboot`), both loaders are signed while the
  trial lasts. With systemd-boot chosen but not staged, this playbook signs
  the Limine that still boots, with a warning; run it again after the switch.
- **Limine**: chosen again, it reverts a switch that hasn't finished
  (`omarchy-boot-switch revert`). Once the switch is finished Limine is gone
  and the play only warns.

Better switched before Secure Boot is turned on in the firmware: a key
problem on the trial boot then shows up as a fallback to Limine, not as a
refused boot.

The Setup Mode check and the key enrollment are the same for both loaders.
Your own keys enrolled with sbctl don't need Omarchy's shim or MOK.

With Secure Boot on, systemd-stub ignores any command line from outside the
image: kernel parameters change only through `/etc/cmdline.d`
(`omarchy-boot-cmdline`) and a rebuild (`omarchy-boot-rebuild`). The Limine
notes below (`hash_mismatch_panic`, the `limine.conf` header) don't apply.

## Step by step

Two runs of the playbook, with a BIOS trip in between — run
`just apply secureboot` the same way both times; it detects which stage
you're at.

### 1st run — preparation

```bash
just apply secureboot
```

With Secure Boot off, the playbook:

1. Confirms the bootloader is Limine + limine-entry-tool (for
   systemd-boot, see [systemd-boot](#systemd-boot): steps 4 and 5 are
   replaced by its own).
2. Installs `sbctl`.
3. Creates `sbctl` keys, if missing.
4. Sets `ENABLE_ENROLL_LIMINE_CONFIG=yes` and `ENABLE_VERIFICATION=yes`
   in `/etc/default/limine`, and `hash_mismatch_panic: yes` in
   `/boot/limine.conf`.
5. Runs `limine-update`, which signs the Limine binary with the new
   keys.
6. Shows `sbctl status` and `sbctl verify`.
7. Detects the firmware is **not in Setup Mode** and stops, with
   instructions.

### BIOS trip #1 — enter Setup Mode

1. Reboot and enter the BIOS/UEFI (F2, F12, Del or Esc during boot,
   depending on the vendor).
2. Go to **Secure Boot** and look for an option like *"Setup Mode"*,
   *"Clear Secure Boot Keys"*, or *"Delete All Secure Boot Keys"*.
3. Clear the existing keys — this enables Setup Mode.
4. Save and reboot back into Linux.

### 2nd run — key enrollment

```bash
just apply secureboot
```

This time the playbook detects Setup Mode and:

1. Unlocks immutable EFI variables, if needed.
2. Enrolls the keys into firmware: `sbctl enroll-keys --microsoft`
   (includes Microsoft's keys, for their-signed drivers/firmware).
3. Shows the result and next steps.

### BIOS trip #2 — enable Secure Boot

1. Reboot, enter the BIOS/UEFI again.
2. **Enable** Secure Boot.
3. Save and reboot.

### Final check

```bash
sbctl status      # should show "Secure Boot: enabled"
bootctl status    # same, under "Secure Boot"
```

If the machine doesn't boot with Secure Boot on, see
[If boot fails](#if-boot-fails) below.

## Important notes

- **`hash_mismatch_panic: yes`** (enabled by this playbook) halts boot
  on a kernel/initrd checksum mismatch. Real integrity protection, but
  it means editing boot files by hand without going through
  limine-entry-tool afterward breaks boot.

- **Silent boot** is Omarchy's own: `timeout: 1` and `quiet: yes`
  in the `limine.conf` header (template and migration `1791898365`). That
  migration edits the file with `sed` and doesn't run `limine-update`, so
  with `ENABLE_ENROLL_LIMINE_CONFIG=yes` any header change it makes leaves
  a stale enrolled checksum: run `run0 limine-update` before rebooting.
  Notes kept from the playbook that used to pin these options:
  - `quiet` only works in the header (before the first entry). With it,
    Limine never clears the framebuffer, so the firmware (BGRT) logo stays
    on screen until Omarchy's boot splash (with the BGRT `Logo.qml`, feature
    `bgrt-theme`) takes over.
  - To reveal the menu during the 1-second window, press ↑, ↓, Home or
    End — not Space: the key that stops the countdown is also fed to the
    menu, and Space/Enter/→ boot the selected entry.
  - Leave `firmware_logo` unset: Limine ignores it under `quiet`, and
    otherwise it recentres the logo away from where the splash's BGRT
    `Logo.qml` expects it.

## If boot fails

A misconfigured Secure Boot setup typically doesn't boot at all (black
screen or a Limine panic) rather than booting halfway — there's no
"partially broken" state. Recovery:

1. Reboot and enter the BIOS/UEFI.
2. **Disable** Secure Boot again — this alone should restore boot.
3. From Linux, run `sbctl verify` to see what's unsigned, and
   `run0 limine-update` to force a re-sign (on systemd-boot,
   `run0 omarchy-boot-sync verify` and `run0 omarchy-boot-sync sync`).
4. Repeat the steps above from where you left off.

No system files are deleted by this process — worst case is not being
able to re-enable Secure Boot until you fix the cause, not data loss
or a reinstall.

## Running again

The playbook is idempotent: rerunning `just apply secureboot` on an
already-configured machine just confirms the state and does nothing
new, except `limine-update` itself (always run, safe by design).
