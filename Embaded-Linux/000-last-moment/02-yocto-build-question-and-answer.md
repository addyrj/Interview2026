# Yocto and cross-compilation Q&A

## Why, when, how, and alternatives · English and Hindi

**Q. Why do teams use Yocto?**

**A.** To build and maintain a Linux image tailored to a product, with explicit control over board support, installed packages, and startup services.

**हिंदी में:** Device की ज़रूरत के हिसाब से अपना Linux image बनाने के लिए। Board configuration, packages और service startup की जानकारी recipes और layers में रखते हैं, ताकि release को दोबारा build और review कर सकें।

**Q. When would you choose Yocto for an embedded project?**

**A.** Choose it when your team owns the OS image and needs board-specific builds or a matching SDK. If the only task is app deployment on a supported vendor image, use that image if it meets the product requirements.

**हिंदी में:** जब पूरी device image आपकी टीम संभालती है और अलग boards के लिए build चाहिए, तब Yocto अच्छा विकल्प है। अगर vendor का supported image पहले से है और सिर्फ app deploy करना है, तो उसी image पर शुरुआत कर सकते हैं।

**Q. How does Yocto help with a C++ service and React dashboard?**

**A.** Use the target SDK to build the service. Package the binary, startup config, and prebuilt React assets, include them in the image, and verify the manifest and sensor-to-UI flow on the board.

**हिंदी में:** C++ service को target SDK से build करें। Service, startup config और React की build files को package करके image में शामिल करें। Manifest से contents जाँचें और board पर sensor से dashboard तक reading test करें।

**Q. What alternatives would you compare?**

**A.** Compare Buildroot for a focused custom image, Debian or the vendor's supported image for app deployment, and OpenWrt for a supported router or network appliance. Compare board support, updates, and ownership costs.

**हिंदी में:** छोटे custom image के लिए Buildroot, supported OS पर app install करने के लिए Debian या vendor image, और router या network appliance के लिए OpenWrt देखें। फैसला board support, updates और maintenance देखकर करें। [Detailed comparison](../02-yocto-build/notes.md#alternatives-and-when-to-choose-them)

## Important scenario Q&A

**Q. Yocto builds successfully but the new service is absent from the image. What evidence do you check?**

**A.** Inspect recipe install output, package ownership and the image manifest. Confirm the running image and test service enablement after boot.

**Q. A target image starts without the new web UI although its recipe built. How do you prove it is the right artifact?**

**A.** Match the build manifest, target version and service web root. A package-only build does not update the installed image. Verify the path and request the UI on target.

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
