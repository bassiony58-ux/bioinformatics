import os
import numpy as np
from fastq_parser import parse_fastq

def compute_qc_metrics(file_path):
    """
    Compute basic QC metrics for a FASTQ file.
    Metrics: Total reads, average read length, GC content, Q20/Q30 percentages.
    """
    total_reads = 0
    total_length = 0
    gc_count = 0
    at_count = 0
    
    q20_bases = 0
    q30_bases = 0
    total_bases = 0
    
    per_base_quality_sums = {}
    per_base_quality_counts = {}

    for read in parse_fastq(file_path):
        total_reads += 1
        seq = read['sequence']
        qual = read['quality']
        
        seq_len = len(seq)
        total_length += seq_len
        
        gc_count += seq.count('G') + seq.count('C')
        at_count += seq.count('A') + seq.count('T')
        
        for i, q in enumerate(qual):
            total_bases += 1
            if q >= 20:
                q20_bases += 1
            if q >= 30:
                q30_bases += 1
                
            if i not in per_base_quality_sums:
                per_base_quality_sums[i] = 0
                per_base_quality_counts[i] = 0
            per_base_quality_sums[i] += q
            per_base_quality_counts[i] += 1
            
    avg_read_length = total_length / total_reads if total_reads > 0 else 0
    gc_content = (gc_count / (gc_count + at_count)) * 100 if (gc_count + at_count) > 0 else 0
    q20_percent = (q20_bases / total_bases) * 100 if total_bases > 0 else 0
    q30_percent = (q30_bases / total_bases) * 100 if total_bases > 0 else 0
    
    # Calculate average quality per base position
    per_base_avg_qual = {i: per_base_quality_sums[i] / per_base_quality_counts[i] 
                         for i in per_base_quality_sums}

    return {
        "Total Reads": total_reads,
        "Average Read Length": avg_read_length,
        "GC Content (%)": gc_content,
        "Q20 (%)": q20_percent,
        "Q30 (%)": q30_percent,
        "Per Base Quality": per_base_avg_qual
    }

def generate_qc_report(metrics, output_file):
    with open(output_file, 'w') as f:
        f.write("Quality Control Report\n")
        f.write("======================\n\n")
        f.write(f"Total Reads: {metrics['Total Reads']}\n")
        f.write(f"Average Read Length: {metrics['Average Read Length']:.2f}\n")
        f.write(f"GC Content (%): {metrics['GC Content (%)']:.2f}\n")
        f.write(f"Q20 (%): {metrics['Q20 (%)']:.2f}\n")
        f.write(f"Q30 (%): {metrics['Q30 (%)']:.2f}\n\n")
        f.write("Per Base Average Quality (First 10 bases):\n")
        for i in range(min(10, len(metrics['Per Base Quality']))):
            f.write(f"Base {i+1}: {metrics['Per Base Quality'][i]:.2f}\n")

if __name__ == "__main__":
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    results_dir = os.path.join(os.path.dirname(__file__), "..", "results")
    os.makedirs(results_dir, exist_ok=True)
    
    for filename in os.listdir(data_dir):
        if filename.endswith(".fastq"):
            file_path = os.path.join(data_dir, filename)
            print(f"Processing {filename}...")
            metrics = compute_qc_metrics(file_path)
            
            report_file = os.path.join(results_dir, f"{os.path.splitext(filename)[0]}_qc_report.txt")
            generate_qc_report(metrics, report_file)
            print(f"Report saved to {report_file}")
