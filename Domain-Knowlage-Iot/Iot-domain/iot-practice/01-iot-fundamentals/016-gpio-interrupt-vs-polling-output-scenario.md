# Q016. GPIO interrupt vs polling — output scenario

## Question

When is an interrupt preferable to polling a GPIO input?

## Answer

An interrupt can wake the processor for infrequent events. Keep its handler short, defer work, and handle debounce. Polling is useful when a fixed sample cadence is simpler or expected.
