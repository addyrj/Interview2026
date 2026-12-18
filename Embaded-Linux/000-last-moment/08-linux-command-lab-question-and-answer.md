# Linux commands and embedded troubleshooting Q&A

## Important scenario Q&A

**Q. An installed executable returns No such file or directory. How do you investigate?**

**A.** Check the file type and executable path, then inspect the ELF or script interpreter and target runtime before replacing the binary.

**Q. Which commands distinguish a missing serial device from a service permission issue?**

**A.** Read kernel logs and inspect the device node, then compare its group and mode with the running service identity. Verify acquisition restores without opening the production port elsewhere.

**Q. What five checks do you start with when a dashboard stops receiving readings?**

**A.** Check the browser stream and last timestamp, then run systemctl status, journalctl for the service, ss for its listener and the documented local health check. Inspect acquisition logs before restarting.

**Q. What do uname -m and uname -r tell you?**

**A.** The machine architecture and the running kernel release. Compare both with the intended artifact and deployment.

**Q. How do journalctl and dmesg differ?**

**A.** journalctl reads the configured journal, including service and kernel entries. dmesg reads the kernel ring buffer. Use service logs for application startup failures and kernel logs for driver or device events.

**Q. How do you narrow service logs to one boot?**

**A.** Use journalctl with -u for the unit and -b for the current boot. Use -b -1 for the previous boot if retained. Limit the output with -n or --since and focus on the incident time.

**Q. What is the difference between an active and an enabled systemd unit?**

**A.** Active describes current runtime state. Enabled describes activation links and startup policy. Inspect MainPID, Result and application readiness separately.

**Q. What does ss -ltnp show?**

**A.** Listening TCP sockets with numeric addresses and process details when available. Confirm the port and bind address. A listener alone does not prove that data is flowing.

**Q. Curl shows health OK but no measurements. What next?**

**A.** Check whether the streaming endpoint sends events, then compare the last valid acquisition timestamp with decoder and queue counters. A web process can remain healthy while acquisition is offline.

**Q. How do you tell whether a device permission error is caused by the service identity?**

**A.** Compare the systemd User and Group, the account's groups and the owner, group and mode of the device node. Check the least-privilege access policy before changing it.

**Q. What can /proc/PID/status and /proc/PID/fd show?**

**A.** The first shows process identity, memory and threads. The second exposes open descriptor links when permitted. Compare counts over time to investigate resources that remain open.

**Q. Why can df show a full filesystem when du does not explain it?**

**A.** Consider mount differences, restricted directories and deleted files still held open. Also check df -i for inode exhaustion.

**Q. A binary exists but won't execute. Which commands help?**

**A.** Use file and readelf -h to check architecture, readelf -l to find the interpreter, and readelf -d for required libraries. Compare with the target image before changing permissions.

**Q. A USB serial device disappears after reconnect. What do you inspect?**

**A.** Check kernel messages, device nodes or supported stable aliases, and device properties. Confirm the acquisition service reopened the correct node. Avoid a second reader on a live port.

**Q. Which commands tell you whether Yocto picked up your layer and append?**

**A.** Run bitbake-layers show-layers, show-recipes and show-appends in the configured build environment. Check the selected recipe and inspect relevant effective variables with bitbake -e.

**Q. A Yocto recipe built but the web assets are missing on the device. What do you check?**

**A.** Verify the recipe's install output, package file ownership and inclusion in the image manifest. Then confirm the deployed revision and the server's configured web root.

**Q. What is the difference between building a recipe, an image and an SDK?**

**A.** A recipe build produces component packages or artifacts. An image assembles packages into a target filesystem and related outputs. The SDK provides a matching toolchain and sysroots for development.
