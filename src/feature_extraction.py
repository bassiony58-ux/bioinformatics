import os
import json
import pandas as pd
from collections import defaultdict
from fastq_parser import parse_fastq

def extract_fastp_features(json_path):
    """Extract features from fastp.json report."""
    if not os.path.exists(json_path):
        return {}
    with open(json_path, 'r') as f:
        data = json.load(f)
    return {
        "total_reads_before": data.get("summary", {}).get("before_filtering", {}).get("total_reads", 0),
        "total_reads_after": data.get("summary", {}).get("after_filtering", {}).get("total_reads", 0),
        "q20_rate_before": data.get("summary", {}).get("before_filtering", {}).get("q20_rate", 0),
        "q30_rate_before": data.get("summary", {}).get("before_filtering", {}).get("q30_rate", 0),
        "gc_content_before": data.get("summary", {}).get("before_filtering", {}).get("gc_content", 0),
        "duplication_rate": data.get("duplication", {}).get("rate", 0)
    }

def get_kmer_frequencies(sequence, k=3):
    """Calculate normalized k-mer frequencies for a sequence."""
    kmers = defaultdict(int)
    num_kmers = len(sequence) - k + 1
    if num_kmers <= 0:
        return kmers
        
    for i in range(num_kmers):
        kmer = sequence[i:i+k]
        kmers[kmer] += 1
        
    # Normalize frequencies
    for kmer in kmers:
        kmers[kmer] /= num_kmers
        
    return dict(kmers)

def extract_all_features(data_dir, results_dir, k=3):
    """Process all samples and extract features and k-mers."""
    records = []
    
    # Pre-define all possible 3-mers for consistent columns
    bases = ['A', 'C', 'G', 'T']
    all_kmers = [b1+b2+b3 for b1 in bases for b2 in bases for b3 in bases]
    
    for filename in os.listdir(data_dir):
        if filename.endswith(".fastq"):
            file_path = os.path.join(data_dir, filename)
            class_label = "Healthy" if "healthy" in filename.lower() else "Disease"
            
            print(f"Extracting features for {filename} ({class_label})...")
            
            # Read sequences and average k-mer frequencies per sample
            total_kmers = defaultdict(float)
            num_reads = 0
            for read in parse_fastq(file_path):
                num_reads += 1
                kmers = get_kmer_frequencies(read['sequence'], k=k)
                for kmer, freq in kmers.items():
                    total_kmers[kmer] += freq
            
            # Average out
            sample_kmers = {kmer: (total_kmers[kmer] / num_reads if num_reads > 0 else 0) for kmer in all_kmers}
            
            # Combine with fastp features if available
            sample_name = os.path.splitext(filename)[0]
            fastp_json = os.path.join(results_dir, f"{sample_name}_fastp.json")
            fastp_features = extract_fastp_features(fastp_json)
            
            # Create record
            record = {"Sample": sample_name, "Class Label": class_label}
            record.update(fastp_features)
            record.update(sample_kmers)
            
            records.append(record)
            
    # Save to CSV
    df = pd.DataFrame(records)
    features_csv = os.path.join(results_dir, "features.csv")
    df.fillna(0, inplace=True) # Fill missing fastp features with 0
    df.to_csv(features_csv, index=False)
    print(f"Features saved to {features_csv}")

if __name__ == "__main__":
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    results_dir = os.path.join(os.path.dirname(__file__), "..", "results")
    os.makedirs(results_dir, exist_ok=True)
    
    extract_all_features(data_dir, results_dir, k=3)
