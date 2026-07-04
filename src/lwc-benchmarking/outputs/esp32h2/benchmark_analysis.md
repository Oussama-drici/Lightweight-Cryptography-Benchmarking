# ESP32-H2 Lightweight Cryptography Benchmark Analysis

## Best Implementation & Optimization for Each Cipher

| Cipher | Best Implementation | Best Optimization | Total Cycles (128B) | Enc Cycles | Dec Cycles |
|--------|---------------------|-------------------|---------------------|------------|------------|
| sparkle-schwaemm256128v2 | opt | O3 | 23,409 | 11,712 | 11,697 |
| xoodyak-xoodyakround3 | ref | O3 | 32,352 | 16,330 | 16,022 |
| gift-cofb | opt32 | O3 | 36,164 | 18,107 | 18,057 |
| ascon-ascon128v12 | ref | O3 | 37,369 | 18,415 | 18,954 |
| tinyjambu-tinyjambu128v2 | rhys | O3 | 46,127 | 22,947 | 23,180 |
| _reference_-aes | mbedtls | O3 | 47,900 | 23,921 | 23,979 |
| grain128aead-grain128aeadv2 | rhys | O3 | 78,033 | 38,906 | 39,127 |
| romulus-romulusn | opt32t | O3 | 78,293 | 39,284 | 39,009 |
| photon-beetle | rhys | O3 | 161,560 | 80,668 | 80,892 |
| craft-craft | craft | O3 | 163,539 | 81,256 | 82,283 |
| isap-isapa128av20 | rhys | O1 | 218,808 | 108,564 | 110,244 |
| qarma64-qarma64 | qarma64 | O3 | 464,150 | 232,063 | 232,087 |
| elephant-elephant160v2 | rhys | Os | 1,646,441 | 822,319 | 824,122 |

## Recommendations

### Top 5 Fastest Ciphers

1. **sparkle-schwaemm256128v2** [opt] @ O3: 23,409 cycles
2. **xoodyak-xoodyakround3** [ref] @ O3: 32,352 cycles
3. **gift-cofb** [opt32] @ O3: 36,164 cycles
4. **ascon-ascon128v12** [ref] @ O3: 37,369 cycles
5. **tinyjambu-tinyjambu128v2** [rhys] @ O3: 46,127 cycles

### Per-Cipher Recommendations

- **sparkle-schwaemm256128v2**: Use `opt` implementation with `-O3` optimization
- **xoodyak-xoodyakround3**: Use `ref` implementation with `-O3` optimization
- **gift-cofb**: Use `opt32` implementation with `-O3` optimization
- **ascon-ascon128v12**: Use `ref` implementation with `-O3` optimization
- **tinyjambu-tinyjambu128v2**: Use `rhys` implementation with `-O3` optimization
- **_reference_-aes**: Use `mbedtls` implementation with `-O3` optimization
- **grain128aead-grain128aeadv2**: Use `rhys` implementation with `-O3` optimization
- **romulus-romulusn**: Use `opt32t` implementation with `-O3` optimization
- **photon-beetle**: Use `rhys` implementation with `-O3` optimization
- **craft-craft**: Use `craft` implementation with `-O3` optimization
- **isap-isapa128av20**: Use `rhys` implementation with `-O1` optimization
- **qarma64-qarma64**: Use `qarma64` implementation with `-O3` optimization
- **elephant-elephant160v2**: Use `rhys` implementation with `-Os` optimization
