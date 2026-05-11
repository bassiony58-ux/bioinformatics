import os
import random

def generate_random_sequence(length, gc_bias=0.5):
    gc_pool = ['G', 'C']
    at_pool = ['A', 'T']
    
    seq = []
    for _ in range(length):
        if random.random() < gc_bias:
            seq.append(random.choice(gc_pool))
        else:
            seq.append(random.choice(at_pool))
    return "".join(seq)

def generate_quality_string(length, min_q=20, max_q=40):
    q_chars = [chr(q + 33) for q in range(min_q, max_q + 1)]
    return "".join(random.choice(q_chars) for _ in range(length))

def generate_fastq(filename, num_reads, read_length, gc_bias, prefix):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w') as f:
        for i in range(num_reads):
            seq_id = f"@{prefix}_{i+1} mock_read"
            seq = generate_random_sequence(read_length, gc_bias)
            plus = "+"
            qual = generate_quality_string(read_length)
            f.write(f"{seq_id}\n{seq}\n{plus}\n{qual}\n")

if __name__ == "__main__":
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    
    # Generate multiple samples for ML
    num_samples_per_class = 10
    
    for i in range(num_samples_per_class):
        # Healthy samples (GC ~ 45%)
        generate_fastq(os.path.join(data_dir, f"healthy_sample_{i+1}.fastq"), num_reads=500, read_length=100, gc_bias=0.45, prefix=f"HEALTHY_{i+1}")
        # Disease samples (GC ~ 60%)
        generate_fastq(os.path.join(data_dir, f"disease_sample_{i+1}.fastq"), num_reads=500, read_length=100, gc_bias=0.60, prefix=f"DISEASE_{i+1}")
        
    print(f"Simulated {num_samples_per_class*2} samples in {data_dir}")
