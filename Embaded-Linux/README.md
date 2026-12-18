# Embedded Linux interview preparation

Prepared for **JR-074207 · Senior Software Engineer, Web Interfaces for Embedded Measuring Systems**. The recruiter described the position as about 80% frontend and 20% embedded Linux and device integration. The supplied description mentions Yocto and C/C++ or Rust. The device, protocol, board and Yocto release are open questions. [Role description](../JD/jd.md)

For a five-hour review, use the [last-minute Q&A](000-last-moment/README.md) alongside the existing [React](../react-next-js/000-last-moment/) and [TypeScript](../Typescript/000-last-moment/) revision pages.

| Study section | What you should be able to explain |
| --- | --- |
| [Embedded Linux](01-embedded-linux/notes.md) | Boot, kernel and user space, processes, device files, service lifecycle and target constraints |
| [Yocto builds](02-yocto-build/notes.md) | Layers, recipes, images, SDK, native builds versus target builds and packaging |
| [Native integration](03-native-integration/notes.md) | C/C++ or Rust fundamentals and a safe interface between a browser and a device service |
| [Measurement and protocols](04-measurement-and-protocols/notes.md) | Samples, units, timing, quality, calibration, framing and transport |
| [React device interface](05-react-device-interface/notes.md) | Typed UI state, live charts, reconnect, authorization and testing |
| [Debugging and release](06-debugging-and-release/notes.md) | A practical investigation, versioning, service deployment and rollback |
| [Mock interview](07-mock-interview/notes.md) | A system design exercise, implementation prompts and experience questions |
| [Cyient interview prep](07-mock-interview/cyient-interview.md) | Reported questions, requirements, qualification tests, compliance matrices and technical leadership |
| [Linux command lab](08-linux-command-lab/notes.md) | Command flags, expected output and troubleshooting on the instrument or Yocto build host |
| [C++ interview](09-cpp-interview/README.md) | Language basics, ownership, STL, concurrency, native device integration and a runnable practice exercise |

## Five hours before the interview

- **90 minutes** · React and TypeScript state, rendering and testing. Explain two decisions from a project you owned.
- **60 minutes** · Sketch the measurement dashboard and practise reconnect, resync and chart performance.
- **75 minutes** · Review boot, systemd, Yocto packaging and cross-compilation.
- **45 minutes** · Work through sample framing and diagnose the fault scenarios.
- **30 minutes** · Rehearse your project ownership story and ask where their team draws the frontend and firmware boundary.

Use the [offline native exercise](03-native-integration/notes.md#offline-c-exercise) for a concrete discussion of the integration boundary. Use the [dashboard walkthrough](05-react-device-interface/notes.md#walkthrough) to connect it to the frontend work.
