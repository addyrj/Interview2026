# Q017. Watchdog timer — what happens output

## Question

What happens when firmware stops feeding its watchdog?

## Answer

After the configured deadline, a hardware watchdog typically resets the system or triggers a configured recovery action. Capture reset cause and avoid an endless reboot cycle after repeated failures.
