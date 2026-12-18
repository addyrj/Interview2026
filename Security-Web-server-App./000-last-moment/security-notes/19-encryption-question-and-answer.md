# Encryption Q&A

## Important scenario Q&A

**Q. A user can decrypt their own data after key rotation but older records fail. What do you inspect?**

**A.** Check recorded key versions and read access to the approved prior keys. Verify old and new fixtures before retiring a key.

## [366. Encryption Basics](../../security-notes/19-encryption/366-encryption-basics.md)

**Q. What should you remember about Encryption Basics?**

**A.** Encryption protects confidentiality under a defined key and threat model. Prefer authenticated encryption.

**Q. How would you verify the defense?**

**A.**

- Choose where encryption occurs and identify which components can decrypt.

## [367. Symmetric vs Asymmetric Encryption](../../security-notes/19-encryption/367-symmetric-vs-asymmetric-encryption.md)

**Q. What should you remember about Symmetric vs Asymmetric Encryption?**

**A.** Symmetric crypto uses shared secrets. Asymmetric crypto uses public and private key pairs.

**Q. How would you verify the defense?**

**A.**

- Explain why protocols often use public-key setup and symmetric data protection.

## [368. AES Encryption — Complete Guide](../../security-notes/19-encryption/368-aes-encryption-complete-guide.md)

**Q. What should you remember about AES Encryption — Complete Guide?**

**A.** AES is a block cipher. Use a vetted authenticated mode and respect nonce requirements.

**Q. How would you verify the defense?**

**A.**

- Review key and nonce handling for every encryption operation.

## [369. RSA Encryption Basics](../../security-notes/19-encryption/369-rsa-encryption-basics.md)

**Q. What should you remember about RSA Encryption Basics?**

**A.** RSA can support encryption or signatures with appropriate schemes and keys.

**Q. How would you verify the defense?**

**A.**

- Verify the library uses the intended scheme and avoid custom padding.

## [370. Hashing vs Encryption](../../security-notes/19-encryption/370-hashing-vs-encryption.md)

**Q. What should you remember about Hashing vs Encryption?**

**A.** Encryption permits authorized recovery. Cryptographic hashes produce fixed-length digests.

**Q. How would you verify the defense?**

**A.**

- Choose storage mechanisms separately for passwords and recoverable business fields.

## [371. MD5 — Why Not to Use](../../security-notes/19-encryption/371-md5-why-not-to-use.md)

**Q. What should you remember about MD5 — Why Not to Use?**

**A.** MD5 is unsuitable when collision resistance is required.

**Q. How would you verify the defense?**

**A.**

- Replace a security-sensitive digest and review compatibility and verification requirements.

## [372. SHA-1 — Why Not to Use](../../security-notes/19-encryption/372-sha-1-why-not-to-use.md)

**Q. What should you remember about SHA-1 — Why Not to Use?**

**A.** SHA-1 is unsuitable for modern collision-resistant signature and integrity requirements.

**Q. How would you verify the defense?**

**A.**

- Inventory legacy signatures and plan an approved migration.

## [373. SHA-256 + SHA-512](../../security-notes/19-encryption/373-sha-256-sha-512.md)

**Q. What should you remember about SHA-256 + SHA-512?**

**A.** SHA-256 and SHA-512 are general-purpose hashing algorithms. Password storage needs a password KDF.

**Q. How would you verify the defense?**

**A.**

- Check an artifact against a digest from a trusted source.

## [374. HMAC — What + Why](../../security-notes/19-encryption/374-hmac-what-why.md)

**Q. What should you remember about HMAC — What + Why?**

**A.** HMAC authenticates a message using a shared key. It does not encrypt the message.

**Q. How would you verify the defense?**

**A.**

- Verify a fixture's signature fails after modifying the message.

## [375. bcrypt Internals](../../security-notes/19-encryption/375-bcrypt-internals.md)

**Q. What should you remember about bcrypt Internals?**

**A.** bcrypt stores a salt and cost with the verification result.

**Q. How would you verify the defense?**

**A.**

- Explain the impact of increasing the work factor on latency and concurrency.

## [376. argon2 Internals](../../security-notes/19-encryption/376-argon2-internals.md)

**Q. What should you remember about argon2 Internals?**

**A.** Argon2 uses configurable memory and computation costs. Argon2id is a password-hashing choice.

**Q. How would you verify the defense?**

**A.**

- Measure verification memory at expected concurrent load.

## [377. Key Derivation Functions](../../security-notes/19-encryption/377-key-derivation-functions.md)

**Q. What should you remember about Key Derivation Functions?**

**A.** A KDF derives keys from input key material with algorithm-specific parameters.

**Q. How would you verify the defense?**

**A.**

- Distinguish password KDFs from derivation using a high-entropy secret.

## [378. Salt + Pepper](../../security-notes/19-encryption/378-salt-pepper.md)

**Q. What should you remember about Salt + Pepper?**

**A.** A salt is per-record public metadata. A pepper is a separate secret that needs a rotation plan.

**Q. How would you verify the defense?**

**A.**

- Explain recovery if a pepper is exposed and which records must change.

## [379. Encryption in Node.js (crypto)](../../security-notes/19-encryption/379-encryption-in-node-js-crypto.md)

**Q. What should you remember about Encryption in Node.js (crypto)?**

**A.** Node.js provides established primitives through its crypto module. Prefer reviewed authenticated schemes.

**Q. How would you verify the defense?**

**A.**

- Test that a modified ciphertext fails verification before returning plaintext.

## [380. Encryption at Rest](../../security-notes/19-encryption/380-encryption-at-rest.md)

**Q. What should you remember about Encryption at Rest?**

**A.** Encryption at rest protects stored material under the attached key policy.

**Q. How would you verify the defense?**

**A.**

- Review whether backups, replicas and snapshots are protected too.

## [381. Encryption in Transit](../../security-notes/19-encryption/381-encryption-in-transit.md)

**Q. What should you remember about Encryption in Transit?**

**A.** Encryption in transit protects traffic between specified endpoints.

**Q. How would you verify the defense?**

**A.**

- Trace all service hops and check which ones actually verify peers.

## [382. End-to-End Encryption Basics](../../security-notes/19-encryption/382-end-to-end-encryption-basics.md)

**Q. What should you remember about End-to-End Encryption Basics?**

**A.** End-to-end encryption limits plaintext to the intended endpoints.

**Q. How would you verify the defense?**

**A.**

- Identify residual metadata and rehearse key loss and device changes.

## [383. Public Key Infrastructure (PKI)](../../security-notes/19-encryption/383-public-key-infrastructure-pki.md)

**Q. What should you remember about Public Key Infrastructure (PKI)?**

**A.** PKI connects certificate issuance, trust anchors, identity and revocation or expiry policy.

**Q. How would you verify the defense?**

**A.**

- Walk through certificate validation for a staging service.

## [384. Digital Signatures](../../security-notes/19-encryption/384-digital-signatures.md)

**Q. What should you remember about Digital Signatures?**

**A.** Digital signatures support integrity and signer verification under a key policy.

**Q. How would you verify the defense?**

**A.**

- Verify a signed fixture and reject a changed artifact.

## [385. PGP Basics](../../security-notes/19-encryption/385-pgp-basics.md)

**Q. What should you remember about PGP Basics?**

**A.** OpenPGP can encrypt and sign messages. Key identity and lifecycle need independent verification.

**Q. How would you verify the defense?**

**A.**

- Rehearse validating a fixture signature from a known public key.

## [386. Key Management](../../security-notes/19-encryption/386-key-management.md)

**Q. What should you remember about Key Management?**

**A.** Key management covers creation, access, usage limits, rotation and destruction.

**Q. How would you verify the defense?**

**A.**

- Map each key to its purpose, authorized consumers and recovery procedure.

## [387. Randomness + Entropy](../../security-notes/19-encryption/387-randomness-entropy.md)

**Q. What should you remember about Randomness + Entropy?**

**A.** Use a cryptographic random source for secrets and security challenges.

**Q. How would you verify the defense?**

**A.**

- Review that secret generation never depends on ordinary application random functions.

## [388. UUID vs ULID Security](../../security-notes/19-encryption/388-uuid-vs-ulid-security.md)

**Q. What should you remember about UUID vs ULID Security?**

**A.** UUIDs and ULIDs often serve as identifiers. Predictability and time leakage depend on their format and generator.

**Q. How would you verify the defense?**

**A.**

- Choose separate authorization credentials when possession conveys privileges.

## [389. Token Generation Security](../../security-notes/19-encryption/389-token-generation-security.md)

**Q. What should you remember about Token Generation Security?**

**A.** Generate opaque security tokens from sufficient cryptographic randomness and give them bounded validity.

**Q. How would you verify the defense?**

**A.**

- Verify reset tokens are one-time and scoped to the intended action.

## [390. OTP Generation Security](../../security-notes/19-encryption/390-otp-generation-security.md)

**Q. What should you remember about OTP Generation Security?**

**A.** One-time codes need attempts, expiry and replay protection. A short code alone is weak.

**Q. How would you verify the defense?**

**A.**

- Test wrong, expired and already-used fixture codes.
