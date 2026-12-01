# Q026. Endianness — big endian vs little endian output

## Question

How is the integer 0x1234 represented in two bytes?

## Answer

Big-endian sends 0x12 then 0x34. Little-endian sends 0x34 then 0x12. Validate byte order explicitly at serialization boundaries.
