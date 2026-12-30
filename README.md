# ABAYOS

**A lightweight cluster manager for Armbian set-top boxes.**

ABAYOS is a web GUI that turns one or more small ARM64 boxes into a
managed home server cluster: per-node CPU, RAM, and storage monitoring,
one-click Docker app installs from the built-in app catalog, multi-user access
control, and plug-and-play node joining. It is designed for people who
have never used Docker, and for hardware that cannot afford heavy
management software — the entire program is a single Python file
(standard library plus PyYAML) with static web assets, and it uses only
tens of megabytes of RAM.

![ABAYOS dashboard](docs/screenshot.png)

> **Project status.** ABAYOS is young software. It is developed and
> tested on Armbian STBs (Amlogic S905X, ~1.9 GB RAM). A two-node
> cluster of physical STBs is verified: pairing, live metrics, app
> install on the second node, cross-node file copy, and per-node
> Connectivity status. Keep backups of anything important, and read
> [Security](#security) before exposing ABAYOS beyond your home
> network.

## Contents

- [Why ABAYOS](#why-abayos)
- [Features](#features)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [First run](#first-run)
- [Installing applications](#installing-applications)
- [Adding a node](#adding-a-node)
- [Connectivity](#connectivity)
- [Users and permissions](#users-and-permissions)
- [Architecture](#architecture)
- [Security](#security)
- [Updating and uninstalling](#updating-and-uninstalling)
- [Backup and restore](#backup-and-restore)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Limitations](#limitations)
- [Contributing](#contributing)
- [License](#license)

## Why ABAYOS

Most home-server dashboards manage a single machine, and every account
is a full administrator. ABAYOS keeps the beginner-friendly model — a
dashboard of app icons and a one-click app store — and adds the pieces
a small multi-box setup needs:

- **Multiple nodes, one dashboard.** Additional STBs join with a pairing
  code and admin approval; there is no Kubernetes, no Swarm, and no
  separate control plane to operate.
- **Real access control.** Admins can do everything; regular users get
  only the permissions an admin grants, enforced in the backend.
- **Honest resource use.** One Python process per node, no database
  server, no build step. It runs comfortably next to your containers on
  a 2 GB box.
- **Existing installs are recognized.** Containers already on the box —
  are detected and shown with their proper names and icons. Nothing has
  to be reinstalled to be managed.

## Features

**Monitoring**
- Live per-node dashboard: CPU and RAM gauges, temperature, load, swap,
  uptime, and per-disk storage with SMART health badges where available.
- Offline nodes are shown as offline. ABAYOS never fails over
  automatically; the admin decides what happens next.

**Applications**
- App Store with a curated catalog filtered to ARM64, loaded
  lazily so the dashboard stays light. Already-installed apps are marked
  as such instead of offering a duplicate install.
- One-click install with automatic or manual node placement (the node
  with the most free RAM is suggested), automatic or manual data folder,
  automatic host-port shifting on conflicts, and regenerated default
  secrets.
- Multi-container apps appear as a single icon with a combined status
  (running / partial / stopped). Start, stop, restart, logs, and
  uninstall act on the whole app in a safe component order; restarting
  never starts a component you deliberately stopped.
- Custom installs from a simple form or your own `docker-compose.yml`,
  with a mandatory preview. Dangerous compose options (`privileged`,
  host networking, `docker.sock` mounts, `build:`, dangerous
  capabilities, host paths outside the app folder, `/DATA`, and `/media`)
  are rejected.
- Update checks against public registries, with one-click updates that
  back up the compose definition and old image first, verify the app
  comes back up, and roll back automatically if it does not.
- App detail view with combined and per-component CPU/RAM, copyable
  access address, mounts, and — for ABAYOS-managed apps — editing the
  host port or data folder without uninstalling.
- Move an ABAYOS-managed app to another node, with checksum-verified
  data transfer and rollback on failure.

**Administration**
- Connectivity menu (admin only): pick a node, then manage its Wi-Fi
  or hotspot. Scan and join Wi-Fi networks (including hidden SSIDs),
  disconnect, toggle the radio, and run a hotspot with a configurable
  name, security mode, and password.
- Multi-user accounts with per-feature permissions; admin-only file
  manager and web terminal.
- Two-panel file manager (source/destination) that copies within a node
  or between nodes, with explicit conflict policies. Sources are never
  deleted.
- USB automount: plug in a flash drive, HDD, or SSD and it mounts under
  `/media/abayos/<label>` and appears in the storage panel and file
  manager. NTFS, exFAT, FAT32, ext2/3/4, XFS, Btrfs, and F2FS are
  supported; already-mounted disks are never double-mounted, and safe
  eject is refused while a running container uses the disk.
- Optional local HTTPS with a self-signed certificate, PWA support, and
  a documented Cloudflare Tunnel + Access setup for remote access.
- Backup and restore of accounts, settings, and app definitions.
- Indonesian and English UI, per-user wallpaper, language, metrics
  interval, and drag-to-reorder app icons.

## Requirements

| Requirement | Notes |
|---|---|
| Operating system | Armbian, Debian, or Ubuntu with **systemd** (the installer assumes `apt`). Primary target: ARM64 Armbian STB. x86_64 also works; other architectures are untested. |
| Privileges | Root (`sudo`) for installation. |
| Docker | Docker Engine with the Compose v2 plugin. If missing, the installer installs `docker.io` and `docker-compose-v2` via apt. |
| Memory | ~512 MB RAM or more for the box overall. ABAYOS itself uses tens of MB; your apps need their own. |
| Port | **80** free for the GUI (the default), or install on another port. |
| Network | Internet access during installation and when installing apps (catalog and images are downloaded). |

The installer also apt-installs any missing dependencies: `python3`,
`python3-yaml`, `openssl` (optional local HTTPS), `smartmontools` (disk
health), and `ntfs-3g` + `exfat-fuse` (USB automount).

## Quick start

On the STB, as root:

```sh
curl -fsSL https://github.com/akbarisnanto/ABAYOS/archive/refs/heads/main.tar.gz | tar xz && cd ABAYOS-main && sudo ./install.sh
```

This downloads the current `main` branch and runs the installer. As with
any download-and-run install, you are trusting this repository; if you
prefer to read the code first, the manual install is three commands:

```sh
git clone https://github.com/akbarisnanto/ABAYOS.git abayos
cd abayos
sudo ./install.sh
```

The installer checks the architecture, distro, systemd, and target port;
installs missing dependencies; copies the program to `/opt/abayos`;
installs the `abayos` systemd service (starts at boot) and the USB
automount rules; waits until the GUI answers; and prints the address to
open. If another program already holds port 80, the
installer stops and names it instead of breaking it. To run ABAYOS
alongside it, install on a different port:

```sh
sudo ABAYOS_PORT=8899 ./install.sh   # then open http://<STB-IP>:8899
```

Re-running the installer is the supported upgrade path: accounts,
settings, and data in `/opt/abayos/data` are preserved.

> Installer messages are currently in Indonesian. The web GUI can be
> switched to English in Settings.

Find the STB's address with `hostname -I` on the box, or in your
router's client list. A DHCP reservation is recommended so the address
does not change.

## First run

1. Open `http://<STB-IP>` (add `:PORT` if you installed on a non-default
   port).
2. Create the first **admin** account. There is no default password;
   choose one of at least 8 characters.
3. Log in. Existing Docker applications are already on the dashboard.

## Installing applications

Open the **App Store** icon, search or pick a category, and click an app
for its description. **Install** opens a short wizard: placement
(automatic, with the freest node suggested, or manual) and data folder
(automatic under `/DATA/AppData/abayos/<app>`, or manual under `/DATA`
or `/media`). ABAYOS pulls the image, shifts conflicting host ports,
regenerates catalog default secrets, starts the app, and shows progress
in the GUI.

For anything not in the catalog, use **Install Custom** (form or pasted
compose file, always previewed first). Day-to-day management lives in
each app's three-dot menu: Open, Start, Stop, Restart, Detail, Logs,
Check Update, Move to Another Node, and Uninstall (admin only).
Uninstall asks before deleting data, and only offers deletion when the
data folder is unambiguously ABAYOS-owned; data on USB disks, shared
folders, and protected apps is never deleted automatically.

## Adding a node

You need a second Armbian/Debian box on the same network with Docker,
Python 3, and PyYAML. Running `sudo ./install.sh` there installs those
dependencies (and a controller GUI you can disable afterwards with
`sudo systemctl disable --now abayos` if the box should only be a node).

1. In ABAYOS, as admin, open **Nodes → Create Pairing Code**.
2. On the new box, with ABAYOS installed at `/opt/abayos`, run the agent once:

   ```sh
   python3 /opt/abayos/abayos.py --agent --controller http://<main-node-IP> --code CODE
   # add :PORT if the controller is not on port 80
   ```

> A node that is already registered but rejected with `401 Unauthorized`
> (for example after the controller lost its state in a power cut): create a
> new pairing code and run the command above on that node again. Passing
> `--code` re-pairs the node and ignores its old token.

3. Back in **Nodes**, approve the pending node. The agent receives its
   token automatically and the node appears on the dashboard.
4. To start the agent at boot, edit `abayos-agent.service` so
   `--controller` points at your main node, then:

   ```sh
   sudo cp abayos-agent.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now abayos-agent
   ```

The agent connects **out** to the controller and opens no listening
port, so no port forwarding is needed on the node. Keep every node on
the same ABAYOS version as the controller; cross-node features refuse
mismatched versions with a clear message rather than failing silently.

### Node storage: eMMC system, SD card for apps

On boxes with small internal eMMC (around 8 GB), a proven layout is:
Armbian and the ABAYOS package on eMMC, and an ext4 SD card as the
app storage. ABAYOS expects app data under `/DATA` (or `/media`), so
mount the card and bind it there, and point Docker's data root at the
card so images do not fill the eMMC:

```sh
# SD card already formatted ext4 and mounted at /data (fstab, nofail)
sudo mkdir -p /data/AppData /data/docker /DATA
sudo mount --bind /data /DATA
echo "/data /DATA none bind,nofail 0 0" | sudo tee -a /etc/fstab
printf '{"data-root":"/data/docker"}\n' | sudo tee /etc/docker/daemon.json
sudo systemctl restart docker
docker info --format '{{.DockerRootDir}}'   # expect /data/docker
```

Note that these boxes boot from SD card first when the card contains a
bootable system; a plain ext4 data card has no boot partition, so the
box keeps booting from eMMC. NTFS/FAT cards can hold plain files but
cannot host Docker data (no Unix permissions or overlay support) —
format app-storage cards ext4.

## Connectivity

Admins can manage each node's network from the Connectivity menu in
the sidebar. Pick a node first, then use the two tabs:

- **Wi-Fi** — scan nearby networks, connect (including hidden SSIDs),
  disconnect, and turn the radio on or off. A wrong password is
  reported as an error and the previous connection is restored; the
  interface never shows a connection that did not actually happen.
- **Hotspot** — set the hotspot name, security mode (open or WPA2),
  and password, then switch it on or off. Turning it off returns the
  node to its Wi-Fi client connection.

Regular users and anonymous visitors have no access to network
settings. Wi-Fi management uses NetworkManager on the node. Hotspot
mode additionally requires a hostapd access-point setup on the node
(`abayos-ap` service with `/etc/abayos-ap/hostapd.conf`), and its
capability depends on the node's wireless chip and driver — for
example, 2.4 GHz-only chips create 2.4 GHz hotspots.

## Users and permissions

Admins manage accounts under **Users**.

- **Admins** can do everything: apps, users, nodes, file manager,
  terminal, and system settings.
- **Regular users** can only use the features an admin grants them
  (view dashboard, manage apps, install apps, view logs). The file
  manager, uninstall, terminal, and system settings are always
  admin-only. Permissions are enforced in the backend, not merely hidden
  in the UI.
- Admins can change roles/permissions and reset passwords. The last
  remaining admin cannot be deleted or demoted.
- Wallpaper, language, metrics interval, and icon order are per user.

## Architecture

ABAYOS is deliberately small:

- **Controller** (main node): serves the GUI and API, holds accounts,
  settings, and the app catalog cache, and coordinates the nodes.
- **Agent** (each additional node): the same `abayos.py` file run with
  `--agent`. It reports metrics and app state, and executes commands
  (install, start/stop, file copy, app move) sent by the controller over
  an outbound connection authenticated with a per-node token.
- **State** is a single JSON file plus app definitions on disk. There is
  no database server and no message broker.
- **Apps** are plain Docker Compose projects. ABAYOS-managed apps carry
  labels and a stored definition; pre-existing containers are detected
  from Docker and any metadata already present on the box.

The trade-off is explicit: no consensus, no automatic failover, and the
controller is a single point of coordination. In return, the whole
system is one readable Python file that a beginner's STB can run without
noticing.

## Security

- Passwords are PBKDF2-hashed. Sessions use HttpOnly cookies, marked
  `Secure` when you log in over HTTPS. Login and pairing attempts are
  rate-limited.
- Nodes join with a short-lived pairing code **plus** admin approval,
  then authenticate with a per-node token. Removing a node invalidates
  its token.
- The web terminal is a real shell running as the ABAYOS process user —
  on an STB, usually **full root**. It is admin-only, never opens
  automatically, closes after 10 minutes idle (2 hours maximum), allows
  at most 2 concurrent sessions, and never logs command contents. Over
  plain HTTP on your LAN it is **not encrypted**.
- **Do not expose ABAYOS directly to the internet** — no router port
  forwarding. For remote access, use a Cloudflare Tunnel **with**
  Cloudflare Access in front of it (a step-by-step guide is built into
  Settings), or a VPN such as Tailscale.
- Local HTTPS (Settings → HTTPS & Remote Access, default port 8443)
  uses a self-signed certificate generated on the server. Your browser
  will warn on first use; proceed only if the address is really your
  server and the SHA-256 fingerprint matches the one ABAYOS shows. HTTP
  on port 80 keeps working and is never force-redirected. With trusted
  HTTPS (for example via a tunnel) ABAYOS can also be installed as a PWA.
- Anyone with admin or install permission is effectively root on the
  box. Grant those permissions only to people you trust.

## Updating and uninstalling

Update by downloading the new version and re-running the installer with
the same options you installed with; accounts, settings, and data are
kept:

```sh
cd abayos && git pull && sudo ./install.sh
```

Update agents on other nodes to the same version afterwards (replace
`/opt/abayos/abayos.py` and the `static` folder, then
`sudo systemctl restart abayos-agent`).

Uninstall from the folder you installed from:

```sh
sudo ./uninstall.sh           # remove the program, keep data
sudo ./uninstall.sh --purge   # also delete ABAYOS data (accounts/settings)
```

Installed Docker apps are **never** removed by the uninstaller. USB
automount rules are removed and ABAYOS mounts under `/media/abayos` are
unmounted.

## Backup and restore

Settings → **Backup & Restore** (admin only) downloads a zip containing
settings, users (password hashes only, never plaintext), per-user icon
order and wallpapers, and app definitions. Sessions, node tokens, the
catalog cache, and app data are not included; the HTTPS private key
never leaves the server. The backup contains password hashes and
possibly secrets from app definitions — store it somewhere safe.

Restore shows a summary first, then requires explicit confirmation and
your admin password. It replaces users and settings and merges app
definitions; containers, app data, and paired nodes are
untouched, and a safety backup of the current state is taken first.

Back up app data folders (`/DATA/AppData/...` and anything on USB
disks) separately — the ABAYOS backup does not cover them.

## Configuration

Configuration is via environment variables (see `config.example.env`).
The installer writes them into the systemd unit; to change them later,
edit `/etc/systemd/system/abayos.service`, then run
`sudo systemctl daemon-reload && sudo systemctl restart abayos`.

| Variable | Default | Meaning |
|---|---|---|
| `ABAYOS_PORT` | `80` | Controller GUI port |
| `ABAYOS_DATA` | `/opt/abayos/data` | State: accounts, settings, wallpapers, catalog cache |
| `ABAYOS_APPS` | `/DATA/AppData/abayos` | Data folders of ABAYOS-installed apps |
| `ABAYOS_INSTALL_DIR` | `/opt/abayos` | Where the installer puts the program |

The optional local HTTPS port (default 8443) is set in Settings, not by
environment variable. Agent mode:
`python3 abayos.py --agent --controller <URL> [--code CODE] [--name NAME]`.

## Troubleshooting

**Port 80 is already used.** Another program holds it;
the installer prints which one. Stop that program, or install ABAYOS on
another port: `sudo ABAYOS_PORT=8899 ./install.sh`.

**Docker is missing or not answering.** The installer apt-installs
Docker if absent. If it warns that Docker is not answering, check
`systemctl status docker` and `journalctl -u docker -n 50`, fix Docker,
then re-run the installer. ABAYOS starts without Docker, but app
features need it.

**The GUI does not open.** On the STB, check `systemctl status abayos`
and `journalctl -u abayos -n 50`, confirm the IP and port
(`hostname -I`), and try `curl http://127.0.0.1/` on the box itself to
separate network problems from ABAYOS problems.

**A new node does not appear.** Confirm the agent can reach the
controller address (same LAN, correct IP and port), the pairing code is
fresh, and you clicked **Approve** under Nodes. Agent errors appear in
its terminal, or in `journalctl -u abayos-agent -n 50` when running as a
service. Repeated wrong codes are rate-limited briefly.

**An installed app does not open.** Check its status badge and logs
(three-dot menu → Logs). If ABAYOS shifted the port on a conflict, use
the address from the app's Detail page. Some apps need a minute on
first start, and a few require HTTPS (for example, Vaultwarden's web
vault refuses plain HTTP) — serve those through a tunnel or HTTPS
hostname.

**The App Store is empty.** The catalog is downloaded on first open.
Check the STB's internet and DNS, then retry; it is cached afterwards.

**A USB disk does not appear.** Encrypted (LUKS) disks and partitions
without a filesystem are not automounted. Check `lsblk -f` to confirm
the disk and filesystem are detected, and that the filesystem is one of
the supported types listed under Features.

**Containers fail to start with an AppArmor error.** On minimal
Armbian images the `apparmor` package may be missing while the kernel
has AppArmor enabled, so Docker cannot load its default profile
(`apparmor_parser: executable file not found`). Install it with
`sudo apt-get install -y apparmor`, then retry. The installer now
includes it. On older Debian releases without a `docker-compose-v2`
package, the installer falls back to the official Compose plugin
binary.

**Forgot the admin password.** There is no email reset. Another admin
can reset it under Users. Otherwise restore from a backup, or start
over with `sudo ./uninstall.sh --purge` and a fresh install — this
deletes accounts and settings, but not your Docker apps or their data.

## Limitations

- Developed and tested mainly on one Armbian STB (Amlogic S905X,
  ~1.9 GB RAM). Other boards and distros are untested.
- Cross-node pairing, metrics, app install, file copy, and Connectivity
  status are verified between two physical STBs. App move between
  physical nodes is verified with a loopback agent and not yet
  re-verified end to end on hardware.
- App updates require public registries; private registries are not
  supported yet.
- Pre-existing (legacy) apps can be managed (start/stop/logs/uninstall), but
  their port and data folder cannot be edited, and they cannot be moved
  between nodes from ABAYOS.
- No automatic failover when a node dies — by design; the admin decides.
- Full PWA installation needs trusted HTTPS or a tunnel. Self-signed
  HTTPS warns in the browser and may only create a home-screen shortcut.
- The app catalog is downloaded at runtime, so the App Store needs
  internet access on first use.

## Contributing

Issues and pull requests are welcome. ABAYOS is intentionally a single
Python file plus static assets with no build step — please keep it that
way, keep the dependency list at PyYAML, and test on the smallest
hardware you have. Bug reports are most useful with your board, Armbian
version, ABAYOS version (Settings → System Info), and the relevant
`journalctl -u abayos` output with secrets removed.

## License

MIT — see [LICENSE](LICENSE).
