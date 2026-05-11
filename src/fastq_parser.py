from Bio import SeqIO

def parse_fastq(file_path):
    """
    Parse a FASTQ file and yield read ID, sequence, and quality scores.
    """
    try:
        for record in SeqIO.parse(file_path, "fastq"):
            # record.id contains the read ID
            # record.seq contains the DNA sequence
            # record.letter_annotations["phred_quality"] contains the list of Phred quality scores
            yield {
                "id": record.id,
                "sequence": str(record.seq),
                "quality": record.letter_annotations["phred_quality"]
            }
    except Exception as e:
        print(f"Error parsing {file_path}: {e}")

if __name__ == "__main__":
    import os
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    sample_file = os.path.join(data_dir, "healthy_sample.fastq")
    
    if os.path.exists(sample_file):
        parser = parse_fastq(sample_file)
        # Print the first 2 reads to verify
        for i in range(2):
            try:
                read = next(parser)
                print(f"Read ID: {read['id']}")
                print(f"Sequence: {read['sequence'][:30]}...")
                print(f"Quality: {read['quality'][:10]}...\n")
            except StopIteration:
                break
    else:
        print(f"Run simulate_data.py first to generate {sample_file}")
