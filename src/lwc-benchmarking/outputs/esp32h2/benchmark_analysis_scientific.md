# ESP32-H2 Lightweight Cryptography - Scientific Benchmark Analysis

## Methodology

Multi-criteria weighted scoring:
- **Mean Performance (50%)**: Average cycles across all message sizes
- **Best-Case Performance (30%)**: Minimum cycles achieved
- **Consistency (20%)**: Coefficient of Variation (lower is more stable)

## Best Implementation by Cipher (Ranked by Mean Performance)

| Rank | Cipher | Implementation | Optimization | Score | Mean Cycles | Median | Min | Std Dev | CV% |
|------|--------|----------------|--------------|-------|-------------|--------|-----|---------|-----|
| 1 | xoodyak-xoodyakround3 | ref | O3 | 1.000 | 25,636 | 24,512 | 12,426 | 10,663 | 41.6% |
| 2 | sparkle-schwaemm256128v2 | opt | O3 | 1.000 | 28,844 | 29,316 | 6,260 | 8,913 | 30.9% |
| 3 | gift-cofb | rhys | O3 | 0.998 | 37,573 | 36,210 | 10,558 | 15,680 | 41.7% |
| 4 | tinyjambu-tinyjambu128v2 | rhys | O3 | 0.930 | 41,141 | 39,441 | 6,073 | 20,980 | 51.0% |
| 5 | _reference_-aes | mbedtls | O2 | 0.999 | 42,469 | 41,227 | 7,558 | 19,069 | 44.9% |
| 6 | grain128aead-grain128aeadv2 | rhys | O3 | 0.862 | 81,392 | 77,498 | 10,992 | 40,710 | 50.0% |
| 7 | craft-craft | craft | O3 | 1.000 | 143,326 | 81,875 | 195 | 336,454 | 234.7% |
| 8 | romulus-romulusn | rhys | O3 | 0.946 | 164,634 | 159,834 | 48,984 | 67,903 | 41.2% |
| 9 | photon-beetle | rhys | O3 | 1.000 | 178,543 | 177,794 | 18,164 | 87,325 | 48.9% |
| 10 | isap-isapa128av20 | rhys | Os | 0.828 | 220,179 | 216,582 | 142,263 | 46,887 | 21.3% |
| 11 | ascon-ascon128v12 | ref | O1 | 0.996 | 233,125 | 237,382 | 120,484 | 24,695 | 10.6% |
| 12 | qarma64-qarma64 | qarma64 | O3 | 1.000 | 406,724 | 232,326 | 342 | 955,118 | 234.8% |
| 13 | elephant-elephant160v2 | rhys | O3 | 0.998 | 1,431,255 | 1,357,298 | 418,034 | 670,943 | 46.9% |

## Recommendations

1. **xoodyak-xoodyakround3**: Use `ref` with `-O3` (Mean: 25,636 cycles, CV: 41.6%)
2. **sparkle-schwaemm256128v2**: Use `opt` with `-O3` (Mean: 28,844 cycles, CV: 30.9%)
3. **gift-cofb**: Use `rhys` with `-O3` (Mean: 37,573 cycles, CV: 41.7%)
4. **tinyjambu-tinyjambu128v2**: Use `rhys` with `-O3` (Mean: 41,141 cycles, CV: 51.0%)
5. **_reference_-aes**: Use `mbedtls` with `-O2` (Mean: 42,469 cycles, CV: 44.9%)

## Notes

- All measurements in CPU cycles at 32 MHz
- CV% (Coefficient of Variation) indicates performance stability
- Lower CV% means more predictable performance
