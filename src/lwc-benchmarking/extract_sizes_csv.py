#!/usr/bin/env python3
import os
import re
import csv
from pathlib import Path

def extract_sizes():
    size_dir = Path(r'c:\Lightweight-Cryptography-Benchmarking\src\lwc-benchmarking\outputs\esp32h2\size')
    output_csv = Path(r'c:\Lightweight-Cryptography-Benchmarking\src\lwc-benchmarking\outputs\esp32h2\implementation_sizes.csv')
    
    # Targets based on legend
    targets = [
        ('ascon', 'ascon128v12', 'ref'),
        ('craft', 'craft-ctr', 'craft'),
        ('elephant', 'elephant160v2', 'rhys'),
        ('gift-cofb', 'giftcofb128v1', 'rhys'),
        ('grain128aead', 'grain128aeadv2', 'rhys'),
        ('isap', 'isapa128av20', 'rhys'),
        ('photon-beetle', 'photonbeetleaead128rate128v1', 'rhys'),
        ('qarma64', 'qarma64-ctr', 'qarma64'),
        ('romulus', 'romulusn', 'rhys'),
        ('sparkle', 'schwaemm256128v2', 'opt'),
        ('tinyjambu', 'tinyjambu128v2', 'rhys'),
        ('xoodyak', 'xoodyakround3', 'ref'),
        ('_reference_', 'aes-gcm', 'mbedtls'),
    ]
    
    opt_flags = ['o1', 'o2', 'o3', 'os']
    
    results = []
    
    # regex for PlatformIO summary lines
    # example: RAM:   [          ]   2.6% (used 8436 bytes from 327680 bytes)
    # example: Flash: [=         ]   9.1% (used 119078 bytes from 1310720 bytes)
    ram_re = re.compile(r'RAM:.*used (\d+) bytes')
    flash_re = re.compile(r'Flash:.*used (\d+) bytes')
    
    for cipher, variant, impl in targets:
        for opt in opt_flags:
            # Specifically target AEAD_BOTH configuration
            pattern = f"{cipher}-{variant}-{impl}-esp32h2-release-{opt}-AEAD_BOTH-out.txt"
            files = list(size_dir.glob(pattern))
            
            if not files:
                 pattern = f"{cipher}-{variant}-{impl}-esp32h2-release-{opt}-*BOTH*.txt"
                 files = list(size_dir.glob(pattern))

            if files:
                filepath = files[0]
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    ram_match = ram_re.search(content)
                    flash_match = flash_re.search(content)
                    
                    if ram_match and flash_match:
                        results.append({
                            'Cipher': cipher,
                            'Variant': variant,
                            'Implementation': impl,
                            'Optimization': opt.upper(),
                            'RAM': int(ram_match.group(1)),
                            'ROM': int(flash_match.group(1))
                        })
                except Exception as e:
                    print(f"Error reading {filepath}: {e}")
            else:
                print(f"Warning: No AEAD_BOTH files found for {cipher}-{variant}-{impl} with -{opt}")

    # Write CSV
    if results:
        fieldnames = ['Cipher', 'Variant', 'Implementation', 'Optimization', 'RAM', 'ROM']
        with open(output_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)
        print(f"Successfully generated {output_csv} with {len(results)} entries.")
    else:
        print("No results found to write.")

if __name__ == '__main__':
    extract_sizes()
