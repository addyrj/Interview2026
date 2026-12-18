# Yocto, BitBake and cross-compilation
# आसान हिंदी में Yocto

## मूल विचार

सोचिए कि आपका device (जैसे measuring instrument) एक छोटा computer है। उसे Linux operating system और आपका app, दोनों चाहिए। **Yocto एक toolkit है जिससे आप पूरा Linux system अपने हिसाब से खुद बनाते हैं**, बजाय किसी ready-made system के।

उदाहरण: होटल से बना-बनाया खाना मँगवाना बनाम लिखी हुई recipe से खुद पकाना। Yocto पूरे खाने की recipe है: kernel, drivers, packages, आपका app और startup services। जो भी यह recipe follow करेगा, उसे हर बार वही नतीजा मिलेगा।

## ज़रूरी शब्द

- **BitBake**: "रसोइया", जो recipes पढ़कर काम करता है।
- **Recipe**: एक software के लिए निर्देश (कैसे download, compile और install करना है)।
- **Layer**: संबंधित recipes का folder (जैसे एक layer board के लिए, एक आपके app के लिए)।
- **Machine configuration**: बताती है कि आप किस board के लिए build कर रहे हैं।
- **Image recipe**: device के operating system में क्या-क्या जाएगा, इसकी अंतिम सूची।
- **SDK**: developers के लिए toolkit, जिससे वे अपने PC पर app को board के लिए compile कर सकें।
- **Cross-compilation**: program को अपने PC पर (जैसे Intel chip) बनाना, लेकिन उसे किसी दूसरी chip (जैसे ARM) पर चलाना।

## उदाहरण: measuring instrument

मान लीजिए device में एक C++ service है जो sensors से reading लेती है, और एक React dashboard है जो उन्हें दिखाता है।

1. Board layer hardware support और kernel सेट करती है।
2. SDK से developers C++ service को board के लिए compile करते हैं।
3. Recipes service, उसकी startup settings और React files को package करती हैं।
4. CI पूरा image बनाता है और उसके अंदर की चीज़ों की सूची (manifest) और build ID रिकॉर्ड करता है।
5. असली device पर test करते हैं: boot होता है या नहीं, service start होती है या नहीं, और असली reading dashboard तक पहुँचती है या नहीं।

फायदा यह है कि हर device पर files हाथ से copy करने की जगह पूरी delivery build configuration में लिखी होती है। अगर image boot हो जाए पर UI न दिखे, तो manifest देखकर पता चल जाता है कि UI package image में था या नहीं।

## कब इस्तेमाल करें, कब नहीं

**Yocto तब चुनें जब:**
- अलग-अलग boards के लिए अपने images चाहिए
- यह तय करना हो कि image में कौन-से packages जाएँ
- CI से बार-बार एक ही configuration पर release बनाना हो

**तब न चुनें जब:** vendor पहले से supported Linux image देता है और आपको सिर्फ React UI या API deploy करना है। Yocto अपनाने पर build का समय, disk space और layers के maintenance का खर्च भी आता है।

## विकल्प

| विकल्प | कब सही है |
| --- | --- |
| **Buildroot** | छोटे या सरल device के लिए custom Linux image, जहाँ पूरी image दोबारा बनाकर deploy करना स्वीकार्य हो |
| **Debian** | board पर Debian चलता हो और package manager से app install करना काफी हो (prototype या gateway के लिए अच्छा)। Driver support अलग से जाँचें |
| **Vendor का image** | ज़रूरी drivers पहले से मौजूद हैं और काम मुख्य रूप से application integration का है। Updates कब और कैसे मिलेंगे, यह vendor से confirm करें |
| **OpenWrt** | device का मुख्य काम routing या networking हो और उसके लिए OpenWrt support उपलब्ध हो |

## Build से device तक

1. Yocto release, board layers, application source और dependencies को pin करें (version fix करें)।
2. Machine, distribution और layers configure करें। Build से पहले जाँचें कि कौन-सी layers active हैं।
3. पहले application package बनाएँ, फिर product image। Manifest देखकर पक्का करें कि binaries, web files और runtime libraries मौजूद हैं।
4. पहले emulator पर (अगर उपलब्ध हो), फिर असली board पर test करें: boot, service, device और network की smoke checks।
5. Image, application और protocol के versions रिकॉर्ड करें। पिछला approved image और recovery का tested तरीका संभालकर रखें।

कुछ मुख्य commands:
- `bitbake-layers show-layers`: active layers दिखाता है।
- `bitbake <image-recipe>`: चुना हुआ image बनाता है।
- `bitbake <image-recipe> -c populate_sdk`: matching SDK बनाता है।

(`<...>` वाली जगह आपको अपना असली नाम डालना है।)

## React UI को package करना

React files को host या CI पर reproducible तरीके से build करें। अगर पूरा firmware एक image के रूप में release होता है, तो versioned UI files और service को साथ में target artifacts की तरह package करें। Recipe service binary, systemd unit और static files को सही जगह install कर सकती है। लेकिन image में वह package वाकई शामिल होना चाहिए, और systemd service के enable होने की जाँच बने हुए image पर करनी चाहिए।

## Cross-compilation और debugging

Cross-compilation का मतलब है एक machine पर build करके दूसरी architecture पर चलाना। हमेशा matching SDK toolchain और sysroot इस्तेमाल करें। `file` या `readelf` से binary की architecture जाँच सकते हैं।

- **"Exec format error"**: binary गलत architecture के लिए बनी है। पहले binary की architecture और board की architecture मिलाकर देखें।
- **File मौजूद है फिर भी "not found"**: आमतौर पर ज़रूरी dynamic loader या runtime library device पर नहीं है।
- **Build सफल, पर UI गायब**: जाँचें कि recipe ने files कहाँ install कीं, manifest में वे हैं या नहीं, और web root सही है या नहीं।
- **SDK shell में चलता है, device पर नहीं**: device की libraries, service की identity, environment और hardware access की तुलना करें।

## Interview के लिए जवाब

"Yocto हम तब चुनते हैं जब app के साथ target board का पूरा Linux image भी control करना हो। मेरे measurement device के उदाहरण में उसी image में C++ service, startup configuration और React dashboard होंगे। CI में image build करके manifest और build ID verify करूँगा, फिर board पर boot और sensor-से-UI तक का flow test करूँगा। अगर पहले से supported vendor image है और सिर्फ app deploy करना है, तो पहले उसी पर integration देखूँगा।"

अगर चाहें तो मैं recipe का एक छोटा सा उदाहरण या build commands को step-by-step समझा सकता हूँ।
The Yocto Project provides tools and metadata conventions for building custom Linux distributions. OpenEmbedded metadata describes the packages and images. BitBake resolves dependencies and executes tasks. Poky is a reference distribution and integration setup. Learn the release the employer uses before relying on a variable, recipe syntax or board setup. [Yocto concepts](https://docs.yoctoproject.org/overview-manual/concepts.html)

## Why and when to use Yocto

**Why use it?** When the team owns the device's operating system image, Yocto lets it describe the board support, kernel configuration, root filesystem, application packages, and startup services as versioned build metadata. This helps the team review changes, build the image in CI, and identify which software shipped on a device.

**हिंदी में — Yocto क्यों इस्तेमाल करें?** जब आपकी टीम को डिवाइस का पूरा Linux image बनाना और संभालना हो, तब Yocto काम आता है। Board support, kernel configuration, ज़रूरी packages, application और startup service को layers और recipes में लिखते हैं। इससे बदलाव review कर सकते हैं और पता लगा सकते हैं कि किसी device पर कौन-सा software version गया था।

**When is it a good fit?** Choose it when you need board-specific images, control over installed components, a matching cross-compilation SDK, or repeatable releases across product variants. Budget for build time, disk space, and metadata maintenance. If the board vendor already supplies a supported image and you only deploy a web app or service on it, deploying to that image may be enough. [Yocto Project introduction](https://docs.yoctoproject.org/overview-manual/yp-intro.html)

**हिंदी में — कब इस्तेमाल करें?** जब अलग-अलग boards के लिए अपने images चाहिए, image में कौन-से packages जाएँ यह तय करना हो, या CI से बार-बार उसी configuration पर release बनाना हो। अगर कंपनी पहले से supported Linux image देती है और आपका काम सिर्फ React UI या API deploy करना है, तो उसी image पर app install करना पर्याप्त हो सकता है। Yocto अपनाने पर build host, समय और layers के maintenance का खर्च भी आता है।

## How Yocto helps on a measuring instrument

Imagine the instrument runs a C++ acquisition service and serves a React dashboard over its local network.

1. The board layer supplies the hardware-specific configuration. The image includes the selected kernel and device support.
2. The matching SDK lets a developer build the C++ service on the host for the target board.
3. Application recipes package the service, its startup configuration, and the prebuilt React files. The image recipe includes those packages.
4. CI builds the specified image and records its package manifest and build ID. On the device, you verify boot, service startup, and a real measurement reaching the dashboard.

**हिंदी में — इससे क्या फायदा हुआ?** हर device पर अलग-अलग files manually copy करने की जगह पूरी delivery build configuration में लिखी गई। अगर नया image boot होता है लेकिन UI नहीं दिखती, तो manifest देखकर पता कर सकते हैं कि UI package image में था या नहीं। अगर C++ service start नहीं होती, तो matching SDK, runtime libraries और सेवा की configuration जाँच सकते हैं। सही image बन जाना पहला check है। असली hardware पर reading आना अलग से test करना पड़ता है।

## Alternatives and when to choose them

| Option | When it fits | हिंदी में |
| --- | --- | --- |
| **Buildroot** | A focused custom Linux image for a small or straightforward appliance. Evaluate its rebuild-based update model against how you intend to deploy and maintain the product. [Buildroot manual](https://buildroot.org/downloads/manual/manual.html) | एक छोटे या कम जटिल device के लिए custom Linux image चाहिए और पूरी image दोबारा बनाकर deploy करने का तरीका स्वीकार्य है। |
| **Debian on a supported board** | A general-purpose Linux user space and package manager are sufficient. Useful for a prototype, gateway, or an application deployed onto an existing OS. Check board and peripheral support separately. [Debian ARM ports](https://www.debian.org/ports/arm/) | Board पर Debian ठीक चलता है और package manager से app या service install करके काम हो सकता है। Driver support और device पर उपलब्ध storage भी जाँचें। |
| **Board vendor’s supported image** | The vendor has already integrated the required drivers and the product team can work within the vendor’s release and update policy. | Vendor image में ज़रूरी drivers पहले से हैं और आपका काम मुख्य रूप से application integration है। Updates कब और कैसे मिलेंगे, यह vendor से confirm करें। |
| **OpenWrt** | The product is primarily a router or network appliance and the target hardware is supported. [OpenWrt project](https://github.com/openwrt/openwrt) | Device का मुख्य काम routing या networking है और उसके लिए OpenWrt support उपलब्ध है। |

**Interview answer in Hindi:** “Yocto हम तब चुनते हैं जब app के साथ target board का पूरा Linux image भी control करना हो। मेरे measurement device के उदाहरण में उसी image में C++ service, startup configuration और React dashboard package होंगे। CI में image build करके manifest और build ID verify करूँगा, फिर board पर boot और sensor-to-UI flow test करूँगा। अगर पहले से supported vendor image है और सिर्फ app deploy करना है, तो पहले उसी पर integration देखूँगा।”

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
