#!/usr/bin/env python3
"""
Scientific Analysis of ESP32-S3 Benchmark Results
Uses multi-criteria statistical analysis for rigorous comparison.
"""

import os
import re
import statistics
from collections import defaultdict
from pathlib import Path
import math

def parse_timing_file(filepath):
    """Parse a timing benchmark file and extract all measurements."""
    if os.path.getsize(filepath) < 100:
        return None
    
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    impl_match = re.search(r'impl\s*=\s*(\S+)', content)
    variant_match = re.search(r'variant\s*=\s*(\S+)', content)
    config_match = re.search(r'config\s*=\s*(\S+)', content)
    
    if not all([impl_match, variant_match, config_match]):
        return None
    
    # Extract all measurements: ad=X msg=Y enc=Z dec=W
    pattern = r'ad=(\d+)\s+msg=(\d+)\s+enc=(\d+)\s+dec=(\d+)'
    matches = re.findall(pattern, content)
    
    if not matches:
        return None
    
    measurements = []
    for ad, msg, enc, dec in matches:
        measurements.append({
            'ad': int(ad),
            'msg': int(msg),
            'enc': int(enc),
            'dec': int(dec),
            'total': int(enc) + int(dec)
        })
    
    return {
        'impl': impl_match.group(1),
        'variant': variant_match.group(1),
        'config': config_match.group(1),
        'measurements': measurements
    }


def compute_statistics(values):
    """Compute comprehensive statistics for a list of values."""
    if not values or len(values) < 2:
        if values:
            return {
                'n': len(values),
                'min': values[0] if values else None,
                'max': values[0] if values else None,
                'mean': values[0] if values else None,
                'median': values[0] if values else None,
                'std': 0,
                'cv': 0,
                'p25': values[0] if values else None,
                'p75': values[0] if values else None,
                'iqr': 0,
            }
        return None
    
    sorted_vals = sorted(values)
    n = len(sorted_vals)
    mean_val = statistics.mean(values)
    std_val = statistics.stdev(values)
    
    # Percentiles
    p25_idx = int(n * 0.25)
    p75_idx = int(n * 0.75)
    
    return {
        'n': n,
        'min': min(values),
        'max': max(values),
        'mean': mean_val,
        'median': statistics.median(values),
        'std': std_val,
        'cv': (std_val / mean_val * 100) if mean_val > 0 else 0,  # Coefficient of Variation
        'p25': sorted_vals[p25_idx],
        'p75': sorted_vals[p75_idx],
        'iqr': sorted_vals[p75_idx] - sorted_vals[p25_idx],  # Interquartile Range
    }


def compute_throughput(cycles, bytes_processed, clock_mhz=240):
    """Compute throughput in bytes/second given cycles and clock frequency.
       Default ESP32-S3 clock is 240MHz.
    """
    if cycles <= 0:
        return 0
    seconds = cycles / (clock_mhz * 1e6)
    return bytes_processed / seconds if seconds > 0 else 0


def normalize_score(value, min_val, max_val, lower_is_better=True):
    """Normalize a value to 0-1 scale. 1 = best, 0 = worst."""
    if max_val == min_val:
        return 1.0
    normalized = (value - min_val) / (max_val - min_val)
    return 1 - normalized if lower_is_better else normalized


def main():
    # Defines the input and output paths
    timing_dir = Path(r'c:\Lightweight-Cryptography-Benchmarking\src\lwc-benchmarking\outputs\esp32s3\timing')
    output_path = Path(r'c:\Lightweight-Cryptography-Benchmarking\src\lwc-benchmarking\outputs\esp32s3\benchmark_analysis_scientific.md')
    
    # Parse all timing files
    cipher_data = defaultdict(list)
    
    print("=" * 120)
    print("ESP32-S3 LIGHTWEIGHT CRYPTOGRAPHY - SCIENTIFIC BENCHMARK ANALYSIS")
    print("=" * 120)
    print()
    
    if not timing_dir.exists():
        print(f"Error: Directory {timing_dir} not found.")
        return

    for filepath in timing_dir.glob('*.txt'):
        result = parse_timing_file(filepath)
        if result and result['measurements']:
            filename = filepath.name
            parts = filename.split('-')
            # Assuming filename format: cipher-variant-impl-platform-config.txt
            # e.g., ascon-ascon128v12-bi32-esp32s3-release-o3.txt
            cipher_key = f"{parts[0]}-{parts[1]}"
            result['filename'] = filename
            cipher_data[cipher_key].append(result)
    
    # Compute comprehensive statistics for each implementation
    analyzed_data = {}
    
    for cipher_key, results in cipher_data.items():
        analyzed_data[cipher_key] = []
        
        for r in results:
            measurements = r['measurements']
            
            # Group by message size categories
            small_msg = [m for m in measurements if m['msg'] <= 64]
            medium_msg = [m for m in measurements if 64 < m['msg'] <= 256]
            large_msg = [m for m in measurements if m['msg'] > 256]
            all_msg = measurements
            
            # Initialize overhead (ad=0, msg=0)
            init_overhead = next((m['total'] for m in measurements if m['ad'] == 0 and m['msg'] == 0), None)
            
            # Compute statistics for different message size groups
            analysis = {
                'impl': r['impl'],
                'config': r['config'],
                'variant': r['variant'],
                'n_samples': len(measurements),
                'init_overhead': init_overhead,
            }
            
            # All messages combined
            all_totals = [m['total'] for m in all_msg]
            all_enc = [m['enc'] for m in all_msg]
            all_dec = [m['dec'] for m in all_msg]
            
            if all_totals:
                analysis['all_stats'] = compute_statistics(all_totals)
                analysis['enc_stats'] = compute_statistics(all_enc)
                analysis['dec_stats'] = compute_statistics(all_dec)
            
            # Small messages (<=64 bytes) - IoT typical
            small_totals = [m['total'] for m in small_msg]
            if small_totals:
                analysis['small_stats'] = compute_statistics(small_totals)
            
            # Medium messages (65-256 bytes)
            medium_totals = [m['total'] for m in medium_msg]
            if medium_totals:
                analysis['medium_stats'] = compute_statistics(medium_totals)
            
            # Large messages (>256 bytes)
            large_totals = [m['total'] for m in large_msg]
            if large_totals:
                analysis['large_stats'] = compute_statistics(large_totals)
            
            # Compute throughput for 128-byte message
            msg128 = next((m for m in measurements if m['ad'] == 0 and m['msg'] == 128), None)
            if msg128:
                analysis['throughput_128B'] = compute_throughput(msg128['total'], 128)
            
            # Compute cycles per byte for consistency analysis
            cpb_values = []
            for m in measurements:
                if m['msg'] > 0:
                    cpb = m['total'] / m['msg']
                    cpb_values.append(cpb)
            if cpb_values:
                analysis['cpb_stats'] = compute_statistics(cpb_values)
            
            analyzed_data[cipher_key].append(analysis)
    
    # ========================================================================
    # MULTI-CRITERIA RANKING
    # ========================================================================
    
    print("=" * 120)
    print("MULTI-CRITERIA STATISTICAL ANALYSIS BY CIPHER")
    print("=" * 120)
    print()
    print("Criteria: Mean, Median, Min, Max, Std Dev, Coefficient of Variation (CV)")
    print("-" * 120)
    
    best_by_cipher = {}
    
    for cipher_key in sorted(analyzed_data.keys()):
        impls = analyzed_data[cipher_key]
        valid_impls = [a for a in impls if 'all_stats' in a and a['all_stats']]
        
        if not valid_impls:
            continue
        
        print(f"\n{'='*100}")
        print(f"CIPHER: {cipher_key}")
        print(f"{'='*100}")
        print()
        
        # Header
        print(f"{'Impl':<18} {'Opt':<5} {'Mean':>12} {'Median':>12} {'Min':>12} {'Max':>12} {'Std':>10} {'CV%':>8}")
        print("-" * 100)
        
        # Sort by mean (primary), then by std (secondary) for stability
        sorted_impls = sorted(valid_impls, key=lambda x: (x['all_stats']['mean'], x['all_stats']['std']))
        
        for a in sorted_impls:
            stats = a['all_stats']
            print(f"{a['impl']:<18} {a['config']:<5} {stats['mean']:>12,.0f} {stats['median']:>12,.0f} "
                  f"{stats['min']:>12,} {stats['max']:>12,} {stats['std']:>10,.0f} {stats['cv']:>7.1f}%")
        
        # Compute multi-criteria scores
        print()
        print("MULTI-CRITERIA RANKING (weighted score, higher = better):")
        print(f"{'Impl':<18} {'Opt':<5} {'Mean Rank':>10} {'MinMax Rank':>12} {'CV Rank':>10} {'Total Score':>12}")
        print("-" * 80)
        
        # Get ranges for normalization
        all_means = [a['all_stats']['mean'] for a in valid_impls]
        all_mins = [a['all_stats']['min'] for a in valid_impls]
        all_cvs = [a['all_stats']['cv'] for a in valid_impls]
        
        min_mean, max_mean = min(all_means), max(all_means)
        min_min, max_min = min(all_mins), max(all_mins)
        min_cv, max_cv = min(all_cvs), max(all_cvs)
        
        impl_scores = []
        for a in valid_impls:
            stats = a['all_stats']
            
            # Normalize scores (0-1, higher = better)
            mean_score = normalize_score(stats['mean'], min_mean, max_mean, lower_is_better=True)
            min_score = normalize_score(stats['min'], min_min, max_min, lower_is_better=True)
            cv_score = normalize_score(stats['cv'], min_cv, max_cv, lower_is_better=True)
            
            # Weighted composite score: Mean (50%) + Min (30%) + CV/Consistency (20%)
            total_score = 0.5 * mean_score + 0.3 * min_score + 0.2 * cv_score
            
            impl_scores.append({
                'impl': a['impl'],
                'config': a['config'],
                'mean_score': mean_score,
                'min_score': min_score,
                'cv_score': cv_score,
                'total_score': total_score,
                'stats': stats
            })
        
        # Sort by total score
        impl_scores.sort(key=lambda x: x['total_score'], reverse=True)
        
        for s in impl_scores:
            print(f"{s['impl']:<18} {s['config']:<5} {s['mean_score']:>10.3f} {s['min_score']:>12.3f} "
                  f"{s['cv_score']:>10.3f} {s['total_score']:>12.3f}")
        
        # Store best
        best = impl_scores[0]
        best_by_cipher[cipher_key] = {
            'impl': best['impl'],
            'config': best['config'],
            'score': best['total_score'],
            'mean': best['stats']['mean'],
            'median': best['stats']['median'],
            'min': best['stats']['min'],
            'std': best['stats']['std'],
            'cv': best['stats']['cv'],
        }
        
        print(f"\n  >> BEST: {best['impl']} with -{best['config']} (score: {best['total_score']:.3f})")
    
    # ========================================================================
    # MESSAGE SIZE ANALYSIS
    # ========================================================================
    
    print()
    print("=" * 120)
    print("BEST IMPLEMENTATION BY MESSAGE SIZE CATEGORY")
    print("=" * 120)
    print()
    print(f"{'Cipher':<35} {'Small (<=64B)':<25} {'Medium (65-256B)':<25} {'Large (>256B)':<25}")
    print("-" * 120)
    
    for cipher_key in sorted(analyzed_data.keys()):
        impls = analyzed_data[cipher_key]
        
        best_small = None
        best_medium = None
        best_large = None
        
        for a in impls:
            if 'small_stats' in a and a['small_stats']:
                if best_small is None or a['small_stats']['mean'] < impls[impls.index(best_small)]['small_stats']['mean'] if best_small else True:
                    if best_small is None or a['small_stats']['mean'] < best_small['small_stats']['mean']:
                        best_small = a
            if 'medium_stats' in a and a['medium_stats']:
                if best_medium is None or a['medium_stats']['mean'] < best_medium['medium_stats']['mean']:
                    best_medium = a
            if 'large_stats' in a and a['large_stats']:
                if best_large is None or a['large_stats']['mean'] < best_large['large_stats']['mean']:
                    best_large = a
        
        small_str = f"{best_small['impl']}/{best_small['config']}" if best_small else "N/A"
        medium_str = f"{best_medium['impl']}/{best_medium['config']}" if best_medium else "N/A"
        large_str = f"{best_large['impl']}/{best_large['config']}" if best_large else "N/A"
        
        print(f"{cipher_key:<35} {small_str:<25} {medium_str:<25} {large_str:<25}")
    
    # ========================================================================
    # FINAL SUMMARY
    # ========================================================================
    
    print()
    print("=" * 120)
    print("FINAL RECOMMENDATIONS (Multi-Criteria Analysis)")
    print("=" * 120)
    print()
    print("Ranking Method: Weighted Composite Score")
    print("  - Mean Performance: 50%")
    print("  - Best-Case (Min): 30%")
    print("  - Consistency (CV): 20%")
    print()
    print(f"{'Rank':<6} {'Cipher':<35} {'Implementation':<20} {'Opt':<6} {'Score':>8} {'Mean Cycles':>14} {'CV%':>8}")
    print("-" * 110)
    
    # Sort all ciphers by their best implementation's mean
    sorted_ciphers = sorted(best_by_cipher.items(), key=lambda x: x[1]['mean'])
    
    for rank, (cipher_key, best) in enumerate(sorted_ciphers, 1):
        print(f"{rank:<6} {cipher_key:<35} {best['impl']:<20} {best['config']:<6} {best['score']:>8.3f} {best['mean']:>14,.0f} {best['cv']:>7.1f}%")
    
    # ========================================================================
    # Save to Markdown
    # ========================================================================
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# ESP32-S3 Lightweight Cryptography - Scientific Benchmark Analysis\n\n")
        
        f.write("## Methodology\n\n")
        f.write("Multi-criteria weighted scoring:\n")
        f.write("- **Mean Performance (50%)**: Average cycles across all message sizes\n")
        f.write("- **Best-Case Performance (30%)**: Minimum cycles achieved\n")
        f.write("- **Consistency (20%)**: Coefficient of Variation (lower is more stable)\n\n")
        
        f.write("## Best Implementation by Cipher (Ranked by Mean Performance)\n\n")
        f.write("| Rank | Cipher | Implementation | Optimization | Score | Mean Cycles | Median | Min | Std Dev | CV% |\n")
        f.write("|------|--------|----------------|--------------|-------|-------------|--------|-----|---------|-----|\n")
        
        for rank, (cipher_key, best) in enumerate(sorted_ciphers, 1):
            f.write(f"| {rank} | {cipher_key} | {best['impl']} | {best['config']} | "
                    f"{best['score']:.3f} | {best['mean']:,.0f} | {best['median']:,.0f} | "
                    f"{best['min']:,} | {best['std']:,.0f} | {best['cv']:.1f}% |\n")
        
        f.write("\n## Recommendations\n\n")
        for rank, (cipher_key, best) in enumerate(sorted_ciphers[:5], 1):
            f.write(f"{rank}. **{cipher_key}**: Use `{best['impl']}` with `-{best['config']}` "
                    f"(Mean: {best['mean']:,.0f} cycles, CV: {best['cv']:.1f}%)\n")
        
        f.write("\n## Notes\n\n")
        f.write("- All measurements in CPU cycles (typically 240 MHz for ESP32-S3)\n")
        f.write("- CV% (Coefficient of Variation) indicates performance stability\n")
        f.write("- Lower CV% means more predictable performance\n")
    
    print()
    print(f"[OK] Scientific analysis saved to: {output_path}")


if __name__ == '__main__':
    main()
