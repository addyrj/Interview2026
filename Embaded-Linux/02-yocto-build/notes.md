# Yocto, BitBake and cross-compilation

The Yocto Project provides tools and metadata conventions for building custom Linux distributions. OpenEmbedded metadata describes the packages and images. BitBake resolves dependencies and executes tasks. Poky is a reference distribution and integration setup. Learn the release the employer uses before relying on a variable, recipe syntax or board setup. [Yocto concepts](https://docs.yoctoproject.org/overview-manual/concepts.html)

| Term | Purpose |
| --- | --- |
| Layer | Organizes metadata for a board, distribution or application feature |
| Recipe | Defines how to fetch, configure, compile, install and package a component |
| Recipe append | Extends matching recipe metadata from another layer |
| Machine configuration | Selects target board and hardware-related build settings |
| Distribution configuration | Defines product policy and distribution choices |
| Image recipe | Chooses packages and filesystem outputs for a deployable image |
| SDK | Supplies a target toolchain and sysroots for application development |

## Build to device

1. Pin the Yocto release, board support layers, application source and dependencies. Record the supported host setup.
2. Configure the machine, distribution and layers. Inspect active layers and resolve recipe selection before building.
3. Build the application package and then the product image. Review the manifest to confirm application binaries, static web assets and runtime dependencies are present.
4. Test an image on a compatible emulator where available and then on a real target. Run boot, service, device and network smoke checks.
5. Record the image, application and protocol versions. Preserve an approved previous image and a tested recovery path.

In a configured build, `bitbake-layers show-layers` lists active layers. `bitbake <image-recipe>` builds the chosen image. `bitbake <image-recipe> -c populate_sdk` builds a matching SDK if supported by the image. Angle-bracket values are placeholders. Follow the project release documentation and use an isolated build directory. [Using the standard SDK](https://docs.yoctoproject.org/sdk-manual/using.html)

## Packaging the browser UI

Build React assets using a reproducible frontend build on the host or in CI. Where the team releases a single firmware image, package the versioned assets and the service as target artifacts together. For a shipped build, record the assets' source revision. During deploy, validate the web root, API base path and backward compatibility. If the device serves the UI and API from the same origin, browser deployment and credential policy can be simpler.

A recipe can install the service binary, unit and static assets in their expected locations, with distinct runtime and build-time dependencies. An image must actually include the package. For a systemd-based product, use the matching Yocto systemd packaging support and verify enablement on the built image. [Yocto classes](https://docs.yoctoproject.org/ref-manual/classes.html#systemd)

## Cross-compilation and debugging

Cross-compiling means building on one host for a different target architecture or ABI. Use the matching SDK toolchain and sysroot. Verify target architecture and ABI with file or readelf on a trusted build artifact. Check that the image contains the expected dynamic loader and runtime libraries.

- **Exec format error** · Compare binary architecture to the target machine before changing service policy.
- **Missing file reported for an existing executable** · Check the ELF interpreter and target runtime if this is a dynamically linked binary.
- **Build succeeds but UI is absent** · Inspect the recipe install location, package manifest and deployed web root.
- **Works in an SDK shell but fails on-device** · Compare target libraries, service identity, environment and hardware integration availability.

Practise explaining where the application package, image and SDK differ. Run a build only after choosing a specific board and supported Yocto release.
