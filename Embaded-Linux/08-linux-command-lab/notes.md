# Linux commands for embedded device work

Use this guide to answer the interview question **“The instrument UI loads, but the measurements stopped. What would you run, and how would you interpret it?”** The command blocks assume an authorized Linux lab or target. The development machine for these notes is macOS. Linux-specific commands belong in a Linux VM or on the device, and systemd commands apply only if the image uses systemd. Some small Yocto images ship BusyBox applets or omit diagnostic tools. Check the image and the command's help before assuming a flag is present.

- **Target:** The instrument's Linux user space, where you inspect boot, services, ports and devices.
- **Build host:** The configured Yocto terminal, where you inspect metadata, task logs and artifacts.
- **Example names:** `instrument-api.service`, `/opt/instrument/bin/instrument-api`, port `8080`, and `/dev/ttyUSB0` are placeholders for your lab.

## 1. Identify the target and its boot state

| Command | What to read in the output |
| --- | --- |
| `uname -m` | Target machine architecture, useful when selecting a build or investigating an executable mismatch |
| `uname -r` | Running kernel release, which can differ from the version you intended to deploy |
| `cat /etc/os-release` | User-space distribution information, when the image provides it |
| `uptime` | Boot age and recent load averages. Compare boot age with the reported failure time |
| `cat /proc/cmdline` | Kernel boot arguments. Review only relevant fields and avoid pasting sensitive values into reports |
| `dmesg | tail -n 40` | Recent kernel messages such as driver initialization, USB disconnects or I/O errors. Access may be restricted |
| `journalctl -k -b --no-pager` | Current-boot kernel journal on a systemd target, if available |

**Example interpretation.** The UI stopped after a reboot. Compare the running kernel and image with the expected release. If the kernel logs show a USB disconnect around the incident, check whether the device node returned and whether the service refound it.

Use `journalctl --list-boots` to see which boots were retained. If old boots are absent, the image may use volatile journal storage or retention may have removed them. [journalctl reference](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

## 2. Files, identity and permissions

| Command | Interpretation |
| --- | --- |
| `ls -l /dev/ttyUSB0` | For a character device, look at type, owner, group, permissions and major/minor numbers |
| `id` or `id instrument` | Effective identity or the named account's configured groups. Compare it with the service's actual identity |
| `stat /opt/instrument/bin/instrument-api` | File metadata such as permissions and modification time |
| `namei -l /opt/instrument/bin/instrument-api` | Permissions at each path component, if installed. Directories must allow traversal |
| `readlink -f /dev/serial/by-id/EXAMPLE` | Resolves an existing stable device alias where the target provides one |
| `find /opt/instrument -maxdepth 2 -type f` | Inspect the installed files in a narrowly scoped directory |
| `grep -n 'listen' /etc/instrument/config.conf` | Locate a known config key. Review logs and configs locally since they can contain sensitive data |

**Example interpretation.** A file can be executable while one of its parent directories denies traversal. A serial read can work in your interactive shell and fail in the service if the unit runs under a different account. Check the service account, applicable policy and device ownership before requesting a narrow permission change.

## 3. Processes, CPU, memory and storage

| Command | Interpretation |
| --- | --- |
| `ps -eo pid,ppid,user,stat,pcpu,pmem,args` | Parent-child relationship, process owner and state. Process arguments can contain sensitive values |
| `top` | Live CPU and memory activity. Watch the system during reproduction |
| `free -h` | Memory totals. Compare available memory instead of treating all page-cache usage as unavailable |
| `cat /proc/meminfo` | Kernel memory counters when ProcFS is mounted |
| `cat /proc/1234/status` | Identity, resident memory and thread count for the actual PID substituted for 1234 |
| `ls -l /proc/1234/fd` | File descriptor links, subject to permissions. Growing counts or repeated open sockets can indicate a leak |
| `df -h` and `df -i` | Filesystem block and inode usage. A filesystem can exhaust inodes even with free bytes |
| `du -sh /var/log` | Space attributed to visible log files under that directory |
| `findmnt -T /var/lib/instrument` | Mount containing the path and its options, if findmnt is installed |
| `lsblk -f` | Local block devices, filesystem types and mount points where supported |

**Example interpretation.** If the API reports a write failure, check whether the data path is mounted read-only, out of blocks or out of inodes. If `df` reports high usage while `du` does not account for it, investigate mounts, permissions and files deleted while still open. `lsof +L1` can help identify the last case if installed and authorized. [Linux ProcFS](https://docs.kernel.org/filesystems/proc.html)

## 4. Inspect systemd services and their logs

```sh
SYSTEM_UNIT=instrument-api.service
systemctl status "$SYSTEM_UNIT" --no-pager
systemctl show "$SYSTEM_UNIT" -p MainPID -p User -p Group -p ExecMainStatus -p Result
systemctl cat "$SYSTEM_UNIT"
journalctl -u "$SYSTEM_UNIT" -b -n 80 --no-pager
journalctl -u "$SYSTEM_UNIT" -b --since '10 minutes ago' --no-pager
```

- `status` shows a summary. `show` returns explicit fields, useful for distinguishing process identity from unit name. `cat` shows the unit and its drop-ins. Compare these with how the process actually runs.
- `-u` selects the unit, `-b` restricts the journal to the current boot, and `-n` limits the output. Use `-f` to follow a short live reproduction, then stop it with Ctrl+C. `-b -1` selects the preceding boot when retained.
- **Active vs enabled:** Active describes current runtime state. Enabled describes configured activation links and does not start a service by itself. Some units have other activation mechanisms.
- **Reload vs restart:** A reload asks a running service to reload configuration if supported. A restart stops and starts the service. `daemon-reload` makes the manager reread unit configuration. Discuss these in the interview and change service state only in the intended lab or an approved runbook.
- **Common case:** A unit is active and keeps restarting, but the API never becomes ready. Inspect exit status, recent journal entries, startup dependencies and repeated failures. Capture evidence before restarting. [systemd service reference](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)

## 5. Trace a local browser/API connection

```sh
ip -brief address
ip route show
ss -ltnp
curl --fail --show-error --max-time 3 http://127.0.0.1:8080/health
curl --no-buffer --max-time 5 http://127.0.0.1:8080/api/events
```

Run the HTTP checks only against your known lab service and substitute documented endpoints. A live SSE stream can hit the intentional five-second curl timeout after delivering events.

| Observation | Next check |
| --- | --- |
| No listener on the documented port | Check process state, startup config and deployment logs |
| Listener binds only to 127.0.0.1 | Direct remote connections cannot use that listener. Check whether a local proxy is the intended entry point |
| Local health works but the browser cannot connect | Compare the browser-facing URL, intended routing, proxy/TLS setup and service bind address |
| Health returns OK but there are no events | Check acquisition counters, last good timestamp, subscriber logs and stream authorization |
| Events arrive in curl but the chart freezes | Compare browser Network events with React state updates. Check parse errors, sequence handling, effect cleanup and buffer limits |

`ss -ltnp` means listening, TCP, numeric addresses/ports and process details where permissions allow. A listening socket proves the process accepted a bind. It does not prove application readiness or that a port is reachable from another host.

## 6. Check a serial device without disrupting acquisition

```sh
ls -l /dev/ttyUSB0
ls -l /dev/serial/by-id/
udevadm info --query=property --name=/dev/ttyUSB0
dmesg | tail -n 40
```

- Node names can change after unplug and reconnect. Use a stable identity or alias when provided by the system and appropriate for the device.
- `udevadm info` reads device properties on systems using udev. Images using a different device manager may omit it.
- Compare the unit's identity with device permissions. A device can enumerate successfully while the application cannot read it or is configured for a different interface.
- Read the documented baud rate, parity and framing from the service configuration. A command such as `stty -F /dev/ttyUSB0 -a` can display Linux terminal settings, but opening a port may affect control lines. Use it only on an isolated lab device with acquisition stopped as appropriate.
- Avoid opening or reading a live serial port while the production acquisition service owns it. A second reader can consume data or change device behavior. Use service logs or a recorded fixture first.

## 7. Inspect an executable before running it

Run these against a trusted build artifact. The SDK may provide target-prefixed binutils tools.

```sh
file /opt/instrument/bin/instrument-api
readelf -h /opt/instrument/bin/instrument-api
readelf -l /opt/instrument/bin/instrument-api
readelf -d /opt/instrument/bin/instrument-api
```

- `readelf -h` shows the ELF class and machine. Compare them with the target and its ABI. A binary can be valid on the build host and incompatible with the instrument.
- `readelf -l` shows program headers, including the interpreter path for a dynamically linked executable when present. If an executable exists but startup says “No such file or directory,” verify the loader or script interpreter.
- `readelf -d` shows dynamic entries including required libraries. Compare them with the target image and runpath. It does not prove that every dependency can be resolved.
- In an authorized lab, `strace` can diagnose a failing file open or network call and show errors like EACCES, ENOENT or ECONNREFUSED. Prefer a test process and a filtered trace. Attaching to a live service can change timing and may capture private data. [GNU readelf](https://sourceware.org/binutils/docs/binutils/readelf.html)

## 8. Yocto build-host commands

Open the correct build environment for the board and release. The example recipe names below are illustrative. Use the project setup instructions for actual paths and image names.

| Command | What you learn |
| --- | --- |
| `bitbake-layers show-layers` | Which layers are enabled and their priorities |
| `bitbake-layers show-recipes instrument-api` | Which matching recipes are visible. Check the selected version and provider separately if there are alternatives |
| `bitbake-layers show-appends` | Which append files match recipes. Check this if your changes appear to be ignored |
| `bitbake -e instrument-api` | Effective environment for the recipe. Review narrowly selected variables locally because the output can include environment details |
| `bitbake -c listtasks instrument-api` | Tasks available for the configured recipe |
| `bitbake instrument-api` | Build the application recipe through its configured default task under the chosen machine and distribution |
| `bitbake instrument-image` | Build the product image, if that recipe exists |
| `bitbake -c populate_sdk instrument-image` | Produce an SDK for the intended target image when supported |

Typical task path: fetch, unpack, patch, configure, compile, install and package. For a failed task, start with the first failing task and the relevant `log.do_*` under the recipe work directory. For a file missing on the target, check that the recipe installed it, a package owns it and the image manifest contains that package. On the build host, the configured package data tool can help trace a target path to a package. [Yocto debugging guide](https://docs.yoctoproject.org/dev-manual/debugging.html)

## 9. Walk through one failure aloud

**Prompt:** After a firmware release, the React dashboard loads but its last good value is ten minutes old.

1. Confirm whether the live request connects and whether its timestamps or sequence numbers advance. Show a stale state in the UI while investigating.
2. Check the local API health and whether its listener matches the configured proxy route.
3. Read the service and kernel logs around the last valid reading. Look for startup errors, device disconnects, denied access and repeated decode failures.
4. If the problem started with a build, compare app, API and firmware versions. Verify the deployed binary architecture and the installed package manifest.
5. Reproduce the failure in a lab, change one confirmed cause, and verify current readings, correct units and recovery after reconnect. Add a test at the failing boundary.

Interview answer: state the observation, the hypothesis, the command you would run and the output that would confirm or weaken the hypothesis. That shows more depth than reciting a list of commands.
