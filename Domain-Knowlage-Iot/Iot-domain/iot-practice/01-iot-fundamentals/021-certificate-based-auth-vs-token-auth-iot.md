# Q021. Certificate-based auth vs token auth IoT

## Question

How do certificate and token credentials differ for fleets?

## Answer

Certificates with proof of private-key possession fit per-device identity and mutual TLS. Tokens require an issuer, protected delivery and expiry. Both designs need provisioning, rotation, scope and revocation.
