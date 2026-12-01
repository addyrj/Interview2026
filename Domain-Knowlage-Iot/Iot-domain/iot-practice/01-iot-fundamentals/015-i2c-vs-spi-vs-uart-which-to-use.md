# Q015. I2C vs SPI vs UART — which to use?

## Question

Which bus would you choose for several low-rate addressed sensors, a fast display and a serial console?

## Answer

I²C often fits a shared addressed sensor bus, SPI often fits high-rate peripherals with chip selects, and UART fits a simple asynchronous console. Compare distance, electrical constraints and board resources.
