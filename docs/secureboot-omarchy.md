# Moving from your own sbctl keys to Omarchy's Secure Boot

A plan for a machine that already runs Omarchy's systemd-boot with Secure Boot
on and your own keys (`just apply secureboot`). Written from a read of
`omarchy-boot-secure` v1.0.5, Omarchy 4.6.0rc3's `omarchy-boot-sync` and
`docs/secure-boot.md`, and run once on a Dell Inspiron 5490 on 2026-12-02:
steps 0 to 6 worked as written, ending in 14 of 14 `status` checks. *Back out*
was never exercised.

## Decide first

| | Your keys (today) | Omarchy's |
|---|---|---|
| Who signs loader and kernel | this machine | Omarchy (HSM) |
| Initramfs and command line | **signed**, inside the UKI | **not signed** (Type 1 entries); only measured into TPM PCR 9 and 12 |
| Kernel lockdown, IOMMU switches, kexec off | lockdown from the firmware | set on the command line and checked |
| Anti-cheat attestation (Fortnite) | not what it expects | what it is built for |
| Snapshots from before | boot | unsigned ones don't boot with Secure Boot on |

On an encrypted disk unlocked by password, an unsigned initramfs lets someone
with the machine in hand replace what asks for the password. Nothing here
checks the TPM measurements at boot. **Unless you need what Omarchy's mode
brings, staying on your own keys is the stronger setup.**

## What `enable` does by itself

With the firmware in User Mode and sbctl's PK and KEK present, in this order:

1. backs up PK, KEK, db and dbx to `/var/lib/omarchy/boot/efivars-backup/`;
2. appends Omarchy's Root CA to db (`sbctl enroll-keys --custom --append
   --partial db`), keeping PK, KEK and your db key, and reads it back;
3. drops the loader and kernel paths from sbctl's database;
4. installs `/etc/initcpio/post/sbctl`, which skips Omarchy-signed kernels;
5. runs `omarchy-boot-sync secure-enable`: Type 1 entries and Omarchy's loader.

No Setup Mode trip is needed. The CA is in db before the loader changes.

## What blocks it today

Its preflight wants the stored kernel and `systemd-bootx64.efi.signed` each to
carry one signature, Omarchy's:

- sbctl's mkinitcpio post hook added a second signature (your db key) to
  `/usr/lib/modules/*/vmlinuz`, which the boot store copied;
- this playbook wrote `systemd-bootx64.efi.signed` with your key, and
  `systemd-boot-omarchy-signed` can't install over it.

## Risk window

From installing the packages until `enable` has finished:

- `systemd-boot-update.service` (enabled) runs `bootctl update` at boot. The
  packaged loader is `262.2-1-omarchy` against `262.2-1-arch` on the ESP, so it
  may be taken as newer and installed **before the firmware trusts it**. Mask
  the service, and don't reboot inside the window.
- Don't run `just apply secureboot` or `omarchy update`.

## Steps

### 0. Before

- Merge this repository's `secureboot` guard.
- Have a bootable Omarchy USB stick, the disk password, and know how to turn
  Secure Boot off in the firmware (Dell: F2 > Boot Configuration > Secure Boot).
  Never choose *Reset All Keys* or *Restore Factory Keys*.
- `omarchy update`, reboot, plug in power.
- Back up:

```bash
run0 sh -c 'umask 077; d=/root/secureboot-backup; mkdir -p $d &&
  cp -a /var/lib/sbctl /var/lib/omarchy/boot/state $d/ &&
  cp /boot/EFI/systemd/systemd-bootx64.efi $d/esp-systemd-bootx64.efi &&
  cp /boot/EFI/BOOT/BOOTX64.EFI $d/esp-BOOTX64.EFI &&
  cp /usr/lib/systemd/boot/efi/systemd-bootx64.efi.signed $d/'
```

### 1. Hold the loader and the signing hook

```bash
run0 systemctl mask systemd-boot-update.service
```

Write the hook `enable` will write anyway, with its marker, so the reinstalled
kernel isn't signed again (`enable` refuses a hook without that marker):

```bash
run0 install -Dm755 /dev/stdin /etc/initcpio/post/sbctl <<'HOOK'
#!/usr/bin/bash
# omarchy-boot-secure managed sbctl post hook
image=$1
[[ -n ${KERNELDESTINATION:-} && -f ${KERNELDESTINATION:-} ]] && image=$KERNELDESTINATION
[[ -n $3 ]] && image=$3
ca=/usr/share/omarchy/default/boot/omarchy-secure-boot-ca.pem
if [[ -s $image ]] && sbverify --cert "$ca" "$image" >/dev/null 2>&1; then
  exit 0
fi
exec /usr/lib/initcpio/post/sbctl "$@"
HOOK
```

### 2. Free the packaged path

Only this entry: the two on the ESP stay signed with your key until `enable`.

```bash
run0 sbctl remove-file /usr/lib/systemd/boot/efi/systemd-bootx64.efi
run0 rm /usr/lib/systemd/boot/efi/systemd-bootx64.efi.signed
```

### 3. Install, with a clean kernel

```bash
run0 pacman -S omarchy-boot-secure systemd-boot-omarchy-signed linux-omarchy linux-omarchy-nvidia-580xx
run0 omarchy-boot-rebuild
```

If pacman would change the kernel's version rather than reinstall it, cancel,
`run0 pacman -Syu`, and start this step again. Leave the NVIDIA package out on
a machine without it.

### 4. Check: stop here unless all of it holds

```bash
run0 sh -c 'for f in /usr/lib/modules/*/vmlinuz /var/lib/omarchy/boot/current/*/vmlinuz \
  /usr/lib/systemd/boot/efi/systemd-bootx64.efi.signed; do echo "== $f"; sbverify --list $f; done'
run0 omarchy-boot-sync verify
run0 omarchy-boot-secure --check
```

Each file lists only `signature 1`, issued by *Omarchy Secure Boot CA*, and
`--check` passes. Other findings it may report get fixed before going on.

### 5. Enable

```bash
run0 omarchy-boot-secure enable
run0 omarchy-boot-sync verify
run0 systemctl unmask systemd-boot-update.service
```

It asks for confirmation; `--yes` skips it. Before the reboot, `status` fails
*IOMMU*, *lockdown* and *kexec disabled*: the running command line is still the
old one. The snapshots from before leave the boot menu.

If `enable` fails, don't reboot until you know at which of its steps: before
the last one the ESP still holds your loader (go to *Back out*).

### 6. Reboot and verify

```bash
run0 omarchy-boot-secure status   # 14 checks
```

Then try a logout and login, suspend and resume, and the NVIDIA GPU. Run
`just apply secureboot` once: it should say Omarchy's Secure Boot is enabled
and end.

## Back out

**Before `enable`** (nothing in the firmware changed):

```bash
run0 pacman -R omarchy-boot-secure systemd-boot-omarchy-signed
run0 rm /etc/initcpio/post/sbctl
run0 systemctl unmask systemd-boot-update.service
just apply secureboot             # writes and tracks the .signed again
run0 omarchy-boot-rebuild
```

**After `enable`**: if it doesn't boot, turn Secure Boot off in the firmware.
Then, booted:

```bash
run0 omarchy-boot-secure disable
run0 pacman -R omarchy-boot-secure systemd-boot-omarchy-signed
just apply secureboot             # signs the ESP's loader with your key again
run0 omarchy-boot-rebuild
```

Check `run0 sbctl verify` and the ESP loader's signature (`sbverify --list`)
before turning Secure Boot back on. The playbook signs only what sbctl doesn't
track yet, so re-sign by hand if the loader still shows Omarchy's signature.
Your keys were never removed; Omarchy's CA stays in db, harmlessly.

## Seen on the run

- Dell's *deployed* mode took the db append from User Mode.
- `systemd-analyze compare-versions` puts `262.2-1-omarchy` above
  `262.2-1-arch`, so masking the update service matters.
- `--check` prints nothing when it passes.
- After the reboot: systemd healthy, `linux-omarchy-nvidia-580xx` loaded on a
  GeForce MX230, `just apply secureboot`'s play ends without signing.

## Not verified

- *Back out*, before or after `enable`.
- The next kernel and systemd updates.
- Suspend and resume.
