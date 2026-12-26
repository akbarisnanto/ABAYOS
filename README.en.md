# ABAYOS

[Bahasa Indonesia](README.md)

![ABAYOS dashboard](docs/screenshot.png)

ABAYOS is a lightweight web-GUI cluster manager for Armbian set-top boxes
(STBs), built for beginners who do not know Docker. It takes over the role
of CasaOS on small ARM64 boxes: a per-node status dashboard (CPU, RAM,
storage), a one-click app store based on the CasaOS catalog (filtered to
ARM64), multi-user access control, an admin-only file manager, a web
terminal, USB automount, and plug-and-play joining of additional nodes.

The whole program is one Python file (standard library + PyYAML) plus
static web assets, and uses only tens of MB of RAM. The **controller**
runs on your main node and serves the GUI on **port 80** by default, like
CasaOS. Other nodes run the same file as an **agent**; the agent does not
listen on a port, it connects out to the controller, so nodes behind NAT
on your LAN still work as long as they can reach the controller.

> **Status:** ABAYOS is young software, developed and tested mainly on one
> Armbian STB (Amlogic S905X, about 1.9 GB RAM). Keep backups of anything
> important, and read the [Security](#security-notes) section before
> exposing it beyond your home network.

## Table of contents

- [Requirements](#requirements)
- [Quick install (one line)](#quick-install-one-line)
- [Manual install from git](#manual-install-from-git)
- [First run: create the admin account](#first-run-create-the-admin-account)
- [Installing apps from the App Store](#installing-apps-from-the-app-store)
- [Adding a second node (plug and play)](#adding-a-second-node-plug-and-play)
- [Users and permissions](#users-and-permissions)
- [File manager](#file-manager)
- [Web terminal](#web-terminal)
- [USB automount](#usb-automount)
- [HTTPS and remote access](#https-and-remote-access)
- [Updating ABAYOS](#updating-abayos)
- [Backup and restore](#backup-and-restore)
- [Uninstalling](#uninstalling)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Security notes](#security-notes)
- [Limitations](#limitations)
- [License](#license)

## Requirements

- An Armbian, Debian, or Ubuntu system with **systemd** (the installer
  assumes apt). The primary target is an ARM64 Armbian STB; x86_64 also
  works, other architectures are untested.
- **Root access** (`sudo`) for installation.
- **Docker with the Compose v2 plugin.** If Docker is missing, the
  installer installs `docker.io` and `docker-compose-v2` via apt for you.
- About **512 MB RAM or more** recommended for the box overall; ABAYOS
  itself uses only tens of MB, but the apps you install need their own
  memory. It runs fine on a 1.9 GB STB alongside several containers.
- **Port 80 free** for the GUI (default). If another program such as
  CasaOS already uses port 80, either stop it first or install ABAYOS on
  a different port (see below).
- Internet access during installation (apt packages) and when installing
  apps (the app catalog and Docker images are downloaded).

The installer also apt-installs anything else that is missing:
`python3`, `python3-yaml`, `openssl` (for optional local HTTPS),
`smartmontools` (disk health), and `ntfs-3g` + `exfat-fuse` (USB
automount).

## Quick install (one line)

Run this on the STB as root. It downloads the latest `main` branch,
unpacks it, and runs the installer:

```sh
curl -fsSL https://github.com/akbarisnanto/ABAYOS/archive/refs/heads/main.tar.gz | tar xz && cd ABAYOS-main && sudo ./install.sh
```

As with any `curl | sh`-style install, you are trusting this repository.
If you prefer to inspect the code first, use the manual install below —
it is only three commands.

When the installer finishes it prints the address to open, for example:

```text
ABAYOS installed and running.
  Open:        http://192.168.1.10
```

(Installer messages are currently in Indonesian; the web GUI itself can
be switched to English in Settings.)

## Manual install from git

```sh
git clone https://github.com/akbarisnanto/ABAYOS.git abayos
cd abayos
sudo ./install.sh
```

What the installer does:

1. Checks that you are root, the port is valid, systemd exists, and warns
   if the architecture or distro is untested.
2. Apt-installs missing dependencies (Python 3, PyYAML, Docker, Compose
   v2, OpenSSL, smartmontools, NTFS/exFAT support) and enables Docker.
3. Checks whether the GUI port is already taken. If another program
   holds port 80, the installer stops and tells you which program it is,
   instead of breaking it.
4. Copies the program to `/opt/abayos`, installs the `abayos` systemd
   service (starts at boot), and sets up USB automount (udev rules).
5. Waits until the GUI answers, then prints the URL and next steps.

### Installing on a different port

If port 80 is taken (for example by CasaOS) and you want to keep both:

```sh
sudo ABAYOS_PORT=8899 ./install.sh
```

Then open `http://<STB-IP>:8899`. Everything else works the same.

### Finding your STB's IP address

On the STB run `hostname -I`, or check your router's client list. A DHCP
reservation in your router is recommended so the address does not change.

## First run: create the admin account

1. Open `http://<STB-IP>` in your browser (add `:PORT` if you installed
   on a non-default port).
2. On first run ABAYOS shows a setup form. Choose a username and a
   password of **at least 8 characters** — this becomes the first
   **admin** account. There is no default password.
3. Log in. You land on the dashboard: your node with live CPU/RAM
   gauges, temperature, load, swap, uptime, storage disks with health
   badges, and your installed apps as icons.

Existing Docker containers are detected automatically, including apps
previously installed with CasaOS (their metadata is read so icons and
names look right). Multi-container apps (for example Immich or LAMP)
appear as a single icon with a combined status: running, partial, or
stopped. The three-dot menu on each app gives Open, Start, Stop,
Restart, Detail, Logs, Check Update, and Uninstall (admin only).
Restarting an app never starts a component you deliberately stopped.

## Installing apps from the App Store

1. Click the **App Store** icon on the dashboard. The catalog (from the
   CasaOS AppStore project, filtered to ARM64) is loaded only when you
   open it, so the dashboard stays light.
2. Search or tap a category chip, then click an app to see its
   description. Apps that are already installed show an **Installed**
   badge and an **Open** button instead of Install.
3. Click **Install**. In the wizard you can choose:
   - **Placement:** automatic (the online node with the most free RAM is
     suggested) or manual node selection.
   - **Data folder:** automatic (under `/DATA/AppData/abayos/<app>`) or a
     manual folder under `/DATA` or `/media`.
4. Confirm. ABAYOS downloads the image, shifts the host port
   automatically if it conflicts with another app, regenerates any
   default secrets from the catalog, and starts the app. Progress is
   shown in the GUI; when it finishes, the app icon appears on the
   dashboard.

**Custom apps:** App Store → **Install Custom** lets you install from a
simple form (name, image, ports, data folder, environment) or by pasting
your own `docker-compose.yml`. Always click **Preview** first to see the
services, ports, volumes, and conflicts. For safety, dangerous compose
options are rejected (`privileged`, host networking, `docker.sock`
mounts, `build:`, dangerous capabilities, host folders outside the app
folder/`/DATA`/`/media`, and similar).

**App updates:** the three-dot menu → **Check Update**, or **Check All
Updates** on the dashboard. Apps with a newer image get an **Update
available** badge. Updating (admin only) backs up the compose definition
and the old image first, recreates only the containers whose image
changed, verifies the app comes back up, and rolls back automatically
if it does not. Private registries that need a login are not supported
yet.

**Uninstalling an app:** three-dot menu → **Uninstall** (admin only).
The confirmation names the app and how many containers will be removed.
Deleting the data folder is only offered when ABAYOS can identify it as
safe; data on USB disks, shared folders, and protected apps is never
deleted automatically.

## Adding a second node (plug and play)

You need a second Armbian/Debian box on the same network, with Docker
installed (or let the ABAYOS installer install it — see below).

1. In ABAYOS, log in as admin and open **Nodes → Create Pairing Code**.
   You get a 6-digit code.
2. On the new box, download ABAYOS the same way as the manual install
   (clone or tarball), then run the agent once with the code:

   ```sh
   python3 abayos.py --agent --controller http://<main-node-IP> --code CODE
   # add :PORT if the controller is not on port 80,
   # e.g. http://192.168.1.10:8899
   ```

   The agent needs Python 3 + PyYAML and Docker on that box. If they are
   missing, run `sudo ./install.sh` there first to install dependencies
   (that also starts a controller GUI on that box; you can stop and
   disable it with `sudo systemctl disable --now abayos` if you only
   want the agent), then run the agent command above.
3. Back in ABAYOS under **Nodes**, the new node appears as pending.
   Click **Approve**. The agent receives its token automatically and
   the node shows up on the dashboard with live metrics and its apps.
4. Make the agent start at boot: copy the program to `/opt/abayos` on
   that box (the installer already did this if you ran it), edit
   `abayos-agent.service` so `--controller` points at your main node,
   then:

   ```sh
   sudo cp abayos-agent.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now abayos-agent
   ```

Notes:

- The agent connects **out** to the controller; it opens no listening
  port, so no port forwarding is needed on the node.
- Keep the agent on the **same ABAYOS version** as the controller;
  features such as app move and cross-node file copy refuse mismatched
  versions with a clear message.
- If a node dies, it is shown **offline** on the dashboard. ABAYOS does
  **not** fail over automatically — the admin decides what to do.
- Apps can be moved between nodes (admin, three-dot menu → **Move to
  Another Node**) and files copied between nodes in the file manager.
  Only ABAYOS-managed/custom apps with an identified data folder can be
  moved; CasaOS/legacy apps cannot.

## Users and permissions

Open **Users** in the side navigation (admin only) to create accounts.

- **Admins** can do everything: install/uninstall apps, manage users and
  nodes, use the file manager and terminal, change system settings.
- **Regular users** can only do what an admin allows, per feature (for
  example: view the dashboard, manage apps, install apps, view logs).
  The file manager, uninstall, terminal, and system settings are always
  admin-only, and permissions are enforced in the backend, not just
  hidden in the UI.
- Admins can edit a user's role/permissions and reset their password
  from the same page. The last remaining admin cannot be deleted or
  demoted, so you cannot lock yourself out that way.
- Every user has their own wallpaper, language (Indonesian/English),
  metrics interval, and app icon order (drag icons to reorder).

## File manager

**Files** in the side navigation (admin only) shows two panels, Source
and Destination. Each panel picks a node and browses folders under
`/DATA` and `/media` only. Select files/folders in the source, open the
destination folder, choose what happens on name conflicts (cancel, skip,
overwrite, or keep both with a new name), and click **Copy to
Destination**. Progress is shown while copying; the source is never
deleted. Copying works within one node and between nodes. Downloads to
your browser are available from the main node.

## Web terminal

**Terminal** in the side navigation (admin only) is a real shell on the
server, running as the ABAYOS process user — on an STB that is usually
**full root**. It does not open automatically; you must click **Open
Terminal** after reading the warning. Sessions close after 10 minutes
idle (2 hours maximum), at most 2 sessions run at once, and command
contents are never logged.

Over plain HTTP on your LAN the terminal traffic is **not encrypted**.
Use local HTTPS or a Cloudflare Tunnel with Access (below) before using
it from outside your home, and never expose it to the internet without
Access in front of it.

## USB automount

Plug a USB flash drive, HDD, or SSD into the main node and it mounts
automatically to `/media/abayos/<label>`, appearing in the Storage panel
and the file manager — no terminal commands needed. NTFS, exFAT, FAT32,
ext2/3/4, XFS, Btrfs, and F2FS are supported. Disks that are already
mounted (for example via `/etc/fstab`) are skipped, never double-mounted.
Before unplugging, an admin clicks the disk → **Safely Eject**; eject is
refused while a running container uses the disk, and the container is
named so you know what to stop.

## HTTPS and remote access

**Local HTTPS (optional):** Settings → **HTTPS & Remote Access** (admin)
enables HTTPS on a separate port (default **8443**) with a self-signed
certificate generated on the server. HTTP on port 80 keeps working and
is never force-redirected. Because the certificate is self-signed, your
browser will warn the first time you open `https://<STB-IP>:8443`;
proceed only if the address is really your server and the SHA-256
fingerprint matches the one shown in ABAYOS Settings.

**Remote access (recommended): Cloudflare Tunnel + Cloudflare Access.**
ABAYOS does not modify your tunnel; set it up in the Cloudflare
dashboard (the same guide is shown in Settings):

1. Zero Trust → Networks → Tunnels → your tunnel → **Public Hostname →
   Add a public hostname**, pick a subdomain and your domain.
2. Service: type **HTTP**, URL `<STB-LAN-IP>` (add `:PORT` if ABAYOS is
   not on port 80).
3. Protect it with **Access**: Zero Trust → Access → Applications → Add
   an application → Self-hosted, same hostname, policy **Allow** only
   for your email. Do not skip this step.
4. Open the new address from anywhere, pass Access, then log in to
   ABAYOS as usual.

This gives you a valid HTTPS address with no browser warning, and the
terminal runs over encrypted WSS. With HTTPS you can also install
ABAYOS as a **PWA** (Chrome Android: ⋮ → Install app; Safari iPhone:
Share → Add to Home Screen). PWA install is not offered over plain HTTP
LAN — that is a browser restriction.

## Updating ABAYOS

Download the new version and run the installer again; your accounts,
settings, and data in `/opt/abayos/data` are kept:

```sh
cd abayos            # your clone
git pull
sudo ./install.sh
```

If you installed from the tarball, download the new tarball, unpack it,
and run `sudo ./install.sh` inside it. Use the same `ABAYOS_PORT` as
before if you installed on a custom port. Update agents on other nodes
to the same version afterwards (replace `/opt/abayos/abayos.py` and the
`static` folder there, then `sudo systemctl restart abayos-agent`).

## Backup and restore

Settings → **Backup & Restore** (admin only):

- **Download Backup** saves a zip with settings, users (password hashes
  only, never plaintext), per-user icon order and wallpapers, and app
  definitions. Login sessions, node/agent tokens, the catalog cache, and
  app data are **not** included. The file contains password hashes and
  possibly secrets from app definitions — store it somewhere safe.
- **Restore from File** shows a summary first, then requires a
  confirmation checkbox and your admin password. Users and settings are
  replaced; app definitions are merged; containers, app data, paired
  nodes, and CasaOS files are untouched. A safety backup of the current
  state is made automatically before restoring.

Back up your app data folders (`/DATA/AppData/...` and anything on USB
disks) separately — ABAYOS backup does not cover them.

## Uninstalling

From the folder you installed from:

```sh
sudo ./uninstall.sh           # remove the program, keep data
sudo ./uninstall.sh --purge   # also delete ABAYOS data (accounts/settings)
```

Installed Docker apps are **never** removed by the uninstaller. USB
automount rules are removed and ABAYOS mounts under `/media/abayos` are
unmounted.

## Configuration

Configuration is via environment variables (see `config.example.env`).
The installer writes them into the systemd unit; edit
`/etc/systemd/system/abayos.service` and run
`sudo systemctl daemon-reload && sudo systemctl restart abayos` to
change them afterwards.

| Variable | Default | Meaning |
|---|---|---|
| `ABAYOS_PORT` | `80` | GUI port of the controller |
| `ABAYOS_DATA` | `/opt/abayos/data` | State: accounts, settings, wallpapers, catalog cache |
| `ABAYOS_APPS` | `/DATA/AppData/abayos` | Data folders of apps installed by ABAYOS |
| `ABAYOS_INSTALL_DIR` | `/opt/abayos` | Where the installer puts the program |

The optional local HTTPS port (default 8443) is changed in Settings, not
by environment variable. Agent mode is started with
`python3 abayos.py --agent --controller <URL> [--code CODE] [--name NAME]`.

## Troubleshooting

**"Port 80 is already used" during install.**
Another program (often CasaOS) holds port 80; the installer prints
which one. Either stop/uninstall that program, or install ABAYOS on
another port: `sudo ABAYOS_PORT=8899 ./install.sh`, then open
`http://<STB-IP>:8899`.

**Docker is not installed / not answering.**
The installer apt-installs Docker if it is missing. If it warns that
Docker is not answering, check `systemctl status docker` and
`journalctl -u docker -n 50`, fix Docker first, then re-run the
installer (it is safe to re-run). ABAYOS itself starts without Docker,
but app features need it.

**The GUI does not open in the browser.**
Check the service on the STB: `systemctl status abayos` and
`journalctl -u abayos -n 50`. Confirm you are using the right IP and
port (`hostname -I` on the STB; port 80 unless you changed it), that
your phone/computer is on the same network, and try
`curl http://127.0.0.1/` on the STB itself to separate network problems
from ABAYOS problems.

**A new node does not appear / pairing fails.**
Make sure the agent can reach the controller address you gave it (same
LAN, correct IP and port), the pairing code is fresh (codes expire;
create a new one if in doubt), and you clicked **Approve** under Nodes.
The agent prints errors in its terminal; when running as a service, see
`journalctl -u abayos-agent -n 50`. Repeated wrong codes are rate-limited
for a short time.

**An installed app does not open.**
Check the app's status badge on the dashboard and its logs (three-dot
menu → Logs). If ABAYOS shifted the port because of a conflict, use the
address from the app's **Detail** page (Copy Address) instead of the
catalog's default port. Some apps need a minute on first start, and a
few need HTTPS (for example Vaultwarden's web vault refuses plain
HTTP) — use the app through a tunnel/HTTPS hostname in that case.

**App Store is empty or fails to load.**
The catalog is downloaded from the internet when you first open the App
Store. Check the STB's internet/DNS connection and try again; the
catalog is cached afterwards.

**USB disk does not appear.**
Give it a few seconds after plugging in. Encrypted (LUKS) disks and
partitions without a filesystem are not automounted. Check
`lsblk -f` on the STB to see whether the disk and filesystem are
detected at all, and make sure the filesystem is one of NTFS, exFAT,
FAT32, ext2/3/4, XFS, Btrfs, or F2FS.

**I forgot the admin password.**
There is no password reset by email. If another admin account exists,
that admin can reset your password under Users. Otherwise, stop ABAYOS
and restore from a backup, or start over by removing the data folder
(`sudo ./uninstall.sh --purge`, then install again) — that deletes all
accounts and settings, but not your Docker apps or their data.

## Security notes

- Passwords are PBKDF2-hashed; sessions use HttpOnly cookies (Secure
  when you log in over HTTPS). Login and pairing attempts are
  rate-limited. Permissions are enforced in the backend.
- Agents join with a short-lived pairing code **plus** admin approval,
  then use a per-node token. Removing a node invalidates its token.
- **Do not expose ABAYOS directly to the internet** (no router port
  forwarding). For remote access use Cloudflare Tunnel **with**
  Cloudflare Access, or a VPN such as Tailscale. Remember the web
  terminal is full root for admins.
- Custom compose installs reject dangerous options, but an admin
  installing apps is still effectively root on the box — only give
  admin/install permission to people you trust.
- Keep ABAYOS and your apps updated, and keep backups of the ABAYOS
  backup zip and your app data somewhere off the STB.

## Limitations

- Built and tested mainly on one Armbian STB (Amlogic S905X, ~1.9 GB
  RAM); other boards and distros are untested. Cross-node app move and
  file copy were tested with a loopback agent, not yet between two
  physical STBs.
- App updates need public registries; private registries are not
  supported yet.
- CasaOS/legacy apps can be managed (start/stop/logs/uninstall) but
  their port/data folder cannot be edited and they cannot be moved
  between nodes from ABAYOS.
- No automatic failover when a node dies — by design; the admin decides.
- Full PWA install needs trusted HTTPS or a tunnel; self-signed HTTPS
  warns in the browser and may only create a home-screen shortcut.
- The app catalog comes from the CasaOS AppStore project (IceWhaleTech)
  and is downloaded at runtime; ABAYOS is not an IceWhale/CasaOS product.

## License

MIT — see [LICENSE](LICENSE). The bundled Montserrat font is licensed
under the SIL Open Font License (see `static/Montserrat-OFL.txt`).
