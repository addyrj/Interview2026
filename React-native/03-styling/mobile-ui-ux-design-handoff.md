# Mobile UI/UX, design handoff and device compatibility

## From requirement to release

Clarify supported platforms, device classes, the user task, loading/empty/error/offline and permission states. Ask the designer for behavior and accessibility acceptance criteria. Turn shared colors, typography and spacing into tokens and reusable components while allowing platform-specific navigation and inputs. [Android design guidance](https://developer.android.com/design) · [Apple Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/)

**हिंदी में।** Figma screen से पहले user flow, loading, error, offline और permission states समझें। Design tokens से components बनाएँ। दोनों platforms पर keyboard, safe area, text scaling, navigation और accessibility जाँचें।

| Requirement | Implementation | Verify |
| --- | --- | --- |
| Responsive layout | Flexbox, wrapping text, safe-area insets and window dimensions | Small Android, large phones, tablet and orientation change if supported |
| Touch and accessibility | Clear labels, roles, focus and adequately sized targets | TalkBack, VoiceOver, large text and reduced motion |
| Form entry | Field-level errors, keyboard-aware container, accessible next/submit flow | Small screen, keyboard open, invalid field and retry |
| Permission handling | Request in context, screen for denied permission, settings path | First launch, denial, permanent denial and return from settings |
| Offline experience | Cached content with freshness indication, durable draft and explicit sync state | Flight mode, process recreation and duplicate retry |
| Platform navigation | Support Android system back and iOS gestures; handle deep links safely | Cold start, signed-out link, back stack and account switch |

## Senior scenario Q&A

**Q. The designer supplies a screen at only one phone size. What do you do?**

**A.** Identify content priorities, define wrapping and overflow behavior, and agree with the designer on compact and expanded layouts. Test actual dimensions and large text instead of copying absolute coordinates.

**Q. An input disappears behind the keyboard on Android. How do you fix it?**

**A.** Reproduce with the actual window and keyboard configuration. Inspect insets, scroll ownership and focused field layout. Choose keyboard-aware resizing or scrolling and test form submission and focus restoration on both platforms.

**Q. A button appears enabled even though the form is saving. What should the UI do?**

**A.** Display an explicit submitting state, prevent unintended duplicate actions, announce the status accessibly, and expose a retry when the operation fails. The server still enforces idempotency.

**Q. A new OS makes the toolbar overlap the status bar.**

**A.** Inspect system insets and native window configuration under the affected OS. Use the supported safe-area provider, and test portrait, landscape, keyboard and any custom native activity.

**Q. A reviewer reports that a visual error message is inaccessible.**

**A.** Associate the message with the relevant field, announce dynamic errors, move focus when appropriate and test with a screen reader. Ensure color is supported by readable text and meaningful state.

**Q. How do you turn a mockup into a reusable component?**

**A.** Identify the stable visual variants and interaction states, give the component a typed props contract, keep domain-specific fetching in its screen or hook and exercise visual and interaction tests on representative devices.
