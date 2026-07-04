# ESP32-S3 Lightweight Cryptography - Scientific Benchmark Analysis

## Methodology

Multi-criteria weighted scoring:
- **Mean Performance (50%)**: Average cycles across all message sizes
- **Best-Case Performance (30%)**: Minimum cycles achieved
- **Consistency (20%)**: Coefficient of Variation (lower is more stable)

## Best Implementation by Cipher (Ranked by Mean Performance)

| Rank | Cipher | Implementation | Optimization | Score | Mean Cycles | Median | Min | Std Dev | CV% |
|------|--------|----------------|--------------|-------|-------------|--------|-----|---------|-----|
| 1 | sparkle-schwaemm256128v2 | opt | O3 | 0.934 | 30,303 | 30,732 | 6,317 | 9,698 | 32.0% |
| 2 | tinyjambu-tinyjambu128v2 | rhys | O3 | 0.968 | 35,130 | 33,832 | 5,107 | 17,794 | 50.7% |
| 3 | gift-cofb | rhys | O3 | 0.990 | 54,144 | 53,811 | 13,612 | 20,596 | 38.0% |
| 4 | _reference_-aes | mbedtls | Os | 0.915 | 63,021 | 43,891 | 8,073 | 85,520 | 135.7% |
| 5 | xoodyak-xoodyakround3 | ref | O3 | 1.000 | 69,438 | 66,277 | 33,051 | 29,619 | 42.7% |
| 6 | ascon-ascon128v12 | bi32 | O1 | 0.829 | 76,529 | 57,832 | 7,914 | 82,820 | 108.2% |
| 7 | grain128aead-grain128aeadv2 | rhys | O2 | 0.854 | 78,768 | 75,208 | 10,120 | 39,767 | 50.5% |
| 8 | isap-isapa128av20 | rhys | O1 | 0.864 | 205,697 | 202,277 | 131,893 | 44,720 | 21.7% |
| 9 | romulus-romulusn | rhys | O3 | 0.966 | 207,983 | 204,173 | 62,257 | 80,166 | 38.5% |
| 10 | photon-beetle | rhys | O3 | 1.000 | 253,545 | 251,766 | 25,278 | 123,799 | 48.8% |
| 11 | elephant-elephant160v2 | rhys | Os | 0.967 | 1,812,552 | 1,719,601 | 527,771 | 851,318 | 47.0% |

## Recommendations

1. **sparkle-schwaemm256128v2**: Use `opt` with `-O3` (Mean: 30,303 cycles, CV: 32.0%)
2. **tinyjambu-tinyjambu128v2**: Use `rhys` with `-O3` (Mean: 35,130 cycles, CV: 50.7%)
3. **gift-cofb**: Use `rhys` with `-O3` (Mean: 54,144 cycles, CV: 38.0%)
4. **_reference_-aes**: Use `mbedtls` with `-Os` (Mean: 63,021 cycles, CV: 135.7%)
5. **xoodyak-xoodyakround3**: Use `ref` with `-O3` (Mean: 69,438 cycles, CV: 42.7%)

## Notes

- All measurements in CPU cycles (typically 240 MHz for ESP32-S3)
- CV% (Coefficient of Variation) indicates performance stability
- Lower CV% means more predictable performance
