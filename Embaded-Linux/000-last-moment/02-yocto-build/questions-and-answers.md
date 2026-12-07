# Yocto and cross-compilation Q&A

**Q. How do Yocto, OpenEmbedded, BitBake and Poky relate?**

**A.** Yocto supplies build tools and conventions, OpenEmbedded provides metadata, BitBake executes tasks, and Poky is a reference integration and distribution setup.

**Q. What is the difference between a layer, recipe and image?**

**A.** A layer groups metadata. A recipe defines how a component is built and packaged. An image recipe selects packages and produces a deployable filesystem or image.

**Q. When would you use a recipe append?**

**A.** Use a matching append to add or override recipe metadata from your own layer. Check that it matches the selected recipe version and that the expected layer is active.

**Q. What does a Yocto SDK give an application developer?**

**A.** A matching cross-toolchain and sysroots for the target. It lets you compile and link against target headers and libraries from a development host.

**Q. How do you package a React dashboard into an instrument image?**

**A.** Build versioned web assets reproducibly, install them with the application package, include the package in the image, and verify the web root and backend contract on target.

**Q. An executable exists but won't start on the device. What do you check?**

**A.** Confirm architecture, ABI and the dynamic loader, then investigate missing runtime libraries, permissions and service environment. Compare the artifact with the target SDK and image.

**Q. Why test on real hardware after an emulator run?**

**A.** An emulator validates boot and general service flows when supported. Real hardware exposes driver, timing, performance and actual instrument interface behavior.
