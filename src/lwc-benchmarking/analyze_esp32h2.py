#!/usr/bin/env python3
"""
Analyze ESP32-H2 benchmark results to find best implementations and optimizations.
"""

import os
import re
from collections import defaultdict
from pathlib import Path

def parse_timing_file(filepath):
    """Parse a timing benchmark file and extract key metrics."""
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # Check for valid results (not just 13 bytes - empty/error files)
    if os.path.getsize(filepath) < 100:
        return None
    
    # Extract metadata
    impl_match = re.search(r'impl\s*=\s*(\S+)', content)
    variant_match = re.search(r'variant\s*=\s*(\S+)', content)
    config_match = re.search(r'config\s*=\s*(\S+)', content)
    
    if not all([impl_match, variant_match, config_match]):
        return None
    
    # Extract all enc/dec measurements
    enc_values = []
    dec_values = []
    
    # Pattern for ad=X msg=Y enc=Z dec=W
    pattern = r'ad=(\d+)\s+msg=(\d+)\s+enc=(\d+)\s+dec=(\d+)'
    matches = re.findall(pattern, content)
    
    if not matches:
        return None
    
    for ad, msg, enc, dec in matches:
        enc_values.append(int(enc))
        dec_values.append(int(dec))
    
    # Calculate key metrics
    # Get specific data points for analysis
    small_msg_enc = []  # msg <= 64
    medium_msg_enc = []  # 64 < msg <= 256
    large_msg_enc = []  # msg > 256
    
    for ad, msg, enc, dec in matches:
        ad, msg, enc, dec = int(ad), int(msg), int(enc), int(dec)
        total = enc + dec
        if msg <= 64:
            small_msg_enc.append(total)
        elif msg <= 256:
            medium_msg_enc.append(total)
        else:
            large_msg_enc.append(total)
    
    # Baseline: ad=0, msg=0 (initialization overhead)
    baseline = None
    for ad, msg, enc, dec in matches:
        if int(ad) == 0 and int(msg) == 0:
            baseline = int(enc) + int(dec)
            break
    
    # Find enc/dec for msg=128, ad=0 (typical benchmark point)
    typical_enc = None
    typical_dec = None
    for ad, msg, enc, dec in matches:
        if int(ad) == 0 and int(msg) == 128:
            typical_enc = int(enc)
            typical_dec = int(dec)
            break
    
    return {
        'impl': impl_match.group(1),
        'variant': variant_match.group(1),
        'config': config_match.group(1),
        'baseline_cycles': baseline,
        'typical_enc': typical_enc,
        'typical_dec': typical_dec,
        'typical_total': (typical_enc + typical_dec) if typical_enc and typical_dec else None,
        'avg_enc': sum(enc_values) / len(enc_values) if enc_values else None,
        'avg_dec': sum(dec_values) / len(dec_values) if dec_values else None,
        'min_enc': min(enc_values) if enc_values else None,
        'small_msg_avg': sum(small_msg_enc) / len(small_msg_enc) if small_msg_enc else None,
        'medium_msg_avg': sum(medium_msg_enc) / len(medium_msg_enc) if medium_msg_enc else None,
        'large_msg_avg': sum(large_msg_enc) / len(large_msg_enc) if large_msg_enc else None,
    }


def analyze_size_files(size_dir):
    """Analyze size benchmark files."""
    size_data = defaultdict(list)
    
    for filepath in Path(size_dir).glob('*.txt'):
        filename = filepath.name
        # Skip error files
        if '-err' in filename or filepath.stat().st_size < 100:
            continue
        
        # Parse filename: cipher-variant-impl-platform-config.txt
        parts = filename.replace('.txt', '').split('-')
        if len(parts) < 5:
            continue
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Look for size info (text, data, bss)
            text_match = re.search(r'\.text\s+(\d+)', content)
            data_match = re.search(r'\.data\s+(\d+)', content)
            bss_match = re.search(r'\.bss\s+(\d+)', content)
            
            if text_match:
                cipher_key = f"{parts[0]}-{parts[1]}"
                size_data[cipher_key].append({
                    'impl': parts[2] if len(parts) > 2 else 'unknown',
                    'config': parts[-1].split('-')[-1] if parts else 'unknown',
                    'text_size': int(text_match.group(1)),
                    'filename': filename
                })
        except Exception as e:
            continue
    
    return size_data


def main():
    timing_dir = Path(r'c:\Lightweight-Cryptography-Benchmarking\src\lwc-benchmarking\outputs\esp32h2\timing')
    
    # Group results by cipher family
    cipher_data = defaultdict(list)
    
    print("=" * 100)
    print("ESP32-H2 LIGHTWEIGHT CRYPTOGRAPHY BENCHMARK ANALYSIS")
    print("=" * 100)
    print()
    
    # Parse all timing files
    for filepath in timing_dir.glob('*.txt'):
        result = parse_timing_file(filepath)
        if result and result['typical_total']:
            # Extract cipher family from filename
            filename = filepath.name
            parts = filename.split('-')
            cipher_family = parts[0]
            cipher_key = f"{parts[0]}-{parts[1]}"
            
            result['filename'] = filename
            cipher_data[cipher_key].append(result)
    
    # Analyze each cipher family
    print("=" * 100)
    print("BEST IMPLEMENTATION & OPTIMIZATION FOR EACH CIPHER")
    print("=" * 100)
    print()
    print(f"{'Cipher':<40} {'Best Impl':<20} {'Best Opt':<8} {'Enc+Dec (128B)':<15} {'Baseline':<12}")
    print("-" * 100)
    
    best_configs = []
    
    for cipher_key in sorted(cipher_data.keys()):
        results = cipher_data[cipher_key]
        
        # Find best by typical total (enc + dec for 128 bytes)
        valid_results = [r for r in results if r['typical_total']]
        if not valid_results:
            continue
        
        best = min(valid_results, key=lambda x: x['typical_total'])
        
        print(f"{cipher_key:<40} {best['impl']:<20} {best['config']:<8} {best['typical_total']:<15,} {best['baseline_cycles'] or 'N/A':<12}")
        
        best_configs.append({
            'cipher': cipher_key,
            'variant': best['variant'],
            'impl': best['impl'],
            'config': best['config'],
            'enc_cycles': best['typical_enc'],
            'dec_cycles': best['typical_dec'],
            'total_cycles': best['typical_total'],
            'baseline': best['baseline_cycles'],
        })
    
    print()
    print("=" * 100)
    print("DETAILED ANALYSIS BY CIPHER FAMILY")
    print("=" * 100)
    
    for cipher_key in sorted(cipher_data.keys()):
        results = cipher_data[cipher_key]
        valid_results = [r for r in results if r['typical_total']]
        if not valid_results:
            continue
        
        print(f"\n{'-' * 80}")
        print(f"CIPHER: {cipher_key}")
        print(f"{'-' * 80}")
        print(f"{'Implementation':<25} {'Opt':<6} {'Enc (128B)':<12} {'Dec (128B)':<12} {'Total':<12} {'Baseline':<10}")
        print("-" * 80)
        
        # Sort by total cycles
        sorted_results = sorted(valid_results, key=lambda x: x['typical_total'])
        
        for r in sorted_results:
            baseline_str = f"{r['baseline_cycles']:,}" if r['baseline_cycles'] else "N/A"
            print(f"{r['impl']:<25} {r['config']:<6} {r['typical_enc']:>10,} {r['typical_dec']:>10,} {r['typical_total']:>10,} {baseline_str:>10}")
        
        # Show improvement percentage vs worst
        if len(sorted_results) > 1:
            best = sorted_results[0]
            worst = sorted_results[-1]
            improvement = ((worst['typical_total'] - best['typical_total']) / worst['typical_total']) * 100
            print(f"\n  -> Best ({best['impl']}/{best['config']}) is {improvement:.1f}% faster than worst ({worst['impl']}/{worst['config']})")
    
    print()
    print("=" * 100)
    print("OPTIMIZATION LEVEL IMPACT ANALYSIS")
    print("=" * 100)
    
    # Group by impl, compare optimizations
    impl_opt_data = defaultdict(lambda: defaultdict(list))
    for cipher_key, results in cipher_data.items():
        for r in results:
            if r['typical_total']:
                impl_key = f"{cipher_key}:{r['impl']}"
                impl_opt_data[impl_key][r['config']].append(r['typical_total'])
    
    opt_summary = {'O1': [], 'O2': [], 'O3': [], 'Os': []}
    
    for impl_key, opt_data in impl_opt_data.items():
        opts = sorted(opt_data.keys())
        if len(opts) >= 2:
            for opt in opts:
                vals = opt_data[opt]
                if vals:
                    opt_summary[opt].append(sum(vals) / len(vals))
    
    print(f"\nAverage cycles by optimization level (lower is better):")
    for opt in ['O1', 'O2', 'O3', 'Os']:
        if opt_summary[opt]:
            avg = sum(opt_summary[opt]) / len(opt_summary[opt])
            print(f"  {opt}: {avg:,.0f} cycles (avg across {len(opt_summary[opt])} implementations)")
    
    print()
    print("=" * 100)
    print("RECOMMENDATIONS SUMMARY")
    print("=" * 100)
    print()
    
    # Sort by performance
    sorted_best = sorted(best_configs, key=lambda x: x['total_cycles'])
    
    print("TOP 5 FASTEST CIPHERS (by enc+dec for 128 bytes):")
    for i, cfg in enumerate(sorted_best[:5], 1):
        print(f"  {i}. {cfg['cipher']} [{cfg['impl']}] @ {cfg['config']}: {cfg['total_cycles']:,} cycles")
    
    print()
    print("CIPHER-SPECIFIC RECOMMENDATIONS:")
    for cfg in sorted_best:
        print(f"  • {cfg['cipher']}: Use '{cfg['impl']}' implementation with '-{cfg['config']}' optimization")
    
    # Save to markdown file
    output_path = Path(r'c:\Lightweight-Cryptography-Benchmarking\src\lwc-benchmarking\outputs\esp32h2\benchmark_analysis.md')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# ESP32-H2 Lightweight Cryptography Benchmark Analysis\n\n")
        f.write("## Best Implementation & Optimization for Each Cipher\n\n")
        f.write("| Cipher | Best Implementation | Best Optimization | Total Cycles (128B) | Enc Cycles | Dec Cycles |\n")
        f.write("|--------|---------------------|-------------------|---------------------|------------|------------|\n")
        
        for cfg in sorted_best:
            f.write(f"| {cfg['cipher']} | {cfg['impl']} | {cfg['config']} | {cfg['total_cycles']:,} | {cfg['enc_cycles']:,} | {cfg['dec_cycles']:,} |\n")
        
        f.write("\n## Recommendations\n\n")
        f.write("### Top 5 Fastest Ciphers\n\n")
        for i, cfg in enumerate(sorted_best[:5], 1):
            f.write(f"{i}. **{cfg['cipher']}** [{cfg['impl']}] @ {cfg['config']}: {cfg['total_cycles']:,} cycles\n")
        
        f.write("\n### Per-Cipher Recommendations\n\n")
        for cfg in sorted_best:
            f.write(f"- **{cfg['cipher']}**: Use `{cfg['impl']}` implementation with `-{cfg['config']}` optimization\n")
    
    print(f"\n[OK] Detailed analysis saved to: {output_path}")


if __name__ == '__main__':
    main()
