# Q024. DMA — what is it, when to use

## Question

Why does DMA help when sampling continuously?

## Answer

DMA can move samples between a peripheral and memory with reduced CPU intervention. Choose buffer ownership and cache-coherency rules and handle completion without overwriting unread data.
