# Embedded Linux fundamentals

An embedded Linux system runs a Linux kernel and a user space tailored to a device. An instrument can use a native service for acquisition and serve a web UI locally or through a gateway. The practical constraints are startup time, available storage and memory, resource isolation, maintenance and recovery without direct physical access.

## Boot and ownership

| Part | Job | Evidence when it fails |
| --- | --- | --- |
| Boot ROM and bootloader | Select and load the bootable software according to the board's boot flow | Boot console, boot slot and board diagnostics |
| Kernel and device description | Initialize drivers and expose interfaces for the selected hardware | Kernel logs, driver status and exposed device paths |
| Root filesystem and init | Supply user-space programs, configuration and service startup | Mount status, init logs and startup dependencies |
| Acquisition and web services | Read the instrument, validate messages and serve the client | Service state, connection logs and valid sample counters |

Device tree describes hardware to the kernel where applicable. A driver exposes a kernel-managed interface. A user-space process may open a device node under /dev or use a subsystem-specific interface. In an interview, say where the board's interface contract ends and where the acquisition service's contract begins.

## Processes, services and storage

A process owns a virtual address space and resources. Threads within the process share memory and need synchronization for mutable state. A file descriptor is a process-local handle to an open file, socket or device interface. Close unused descriptors and design shutdown so a blocked read or network wait can finish or time out.

A systemd unit describes how a process is started, its dependencies, identity, restart policy and environment. Ordering and dependency relationships differ. An active unit does not prove it can read samples. Expose readiness based on initialized dependencies and freshness separately from process liveness. [systemd service reference](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)

Distinguish read-only root filesystems from persistent data partitions and temporary RAM-backed filesystems. Decide where configuration, firmware state, logs and cached readings live. Bound writes on flash and verify behavior after restart or loss of power.

## Read-only Linux checks

Run these on a Linux test system where the service and permissions exist. Substitute the real unit name.

```sh
uname -m
systemctl status instrument-api.service
journalctl -u instrument-api.service -b -n 100 --no-pager
ss -ltn
df -h
```

Start with uptime, service state and listening ports. Compare the current logs with the time the readings stopped. Check which process owns the hardware interface and whether the service account can access its required device node. Collect evidence before restarting anything.

## Interview exercise

A chart stops updating while the page still loads. The page can be served even if the acquisition service is unhealthy. Check browser stream errors and the timestamp of the last valid sample, then trace the web gateway, service readiness and device input separately. An initialization issue and a fault during operation require different evidence.

## Describe your Linux project experience

**Q. Can you describe any projects or experiences you have had working with Linux?**

**Answer.** Pick one project you can explain clearly in about a minute. Lead with the environment and your responsibility. Then describe a deployment, automation improvement, or fault you handled and how you verified the outcome.

> In [real project], I used [Linux distribution or environment] for [development, deployment, or device integration]. I personally owned [your responsibility]. When [specific issue] happened, I checked [command, log, or metric you actually used]. That showed [observation]. I changed [what you did] and verified it by [test or follow-up evidence]. I documented [runbook, rollback, or regression check] for the team.

Fill in the years, distribution, tools, and outcome from your own experience. Use a measured improvement only if you can explain its baseline. If your Linux work was application deployment or CI, say so and distinguish it from cross-compiling, board bring-up, or maintaining Yocto images.

**Example to rehearse if it matches your background.** An app on Linux served static pages while API requests failed after a release. Use the [Linux command lab](../08-linux-command-lab/notes.md#5-trace-a-local-browserapi-connection) to explain comparing service logs, the listening port, and the local health endpoint. Describe how you separated a routing error from a failed service start and verified a browser request after the fix.

**Likely follow-ups.** Which service did you personally configure? Which evidence ruled out the alternative cause? What would change if the same service ran on a constrained target board?
