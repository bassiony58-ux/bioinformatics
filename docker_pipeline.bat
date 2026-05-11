@echo off
REM Dockerized QC and Trimming Pipeline
REM This script assumes Docker is installed and running.

set DATA_DIR=%cd%\data
set RESULTS_DIR=%cd%\results

echo Running FastQC on raw data...
docker run --rm -v "%DATA_DIR%:/data" -v "%RESULTS_DIR%:/results" staphb/fastqc fastqc /data/healthy_sample.fastq /data/disease_sample.fastq -o /results

echo Running Fastp to trim adapters and filter low-quality reads...
docker run --rm -v "%DATA_DIR%:/data" -v "%RESULTS_DIR%:/results" biocontainers/fastp:v0.20.1_cv1 fastp -i /data/healthy_sample.fastq -o /data/healthy_trimmed.fastq -j /results/healthy_fastp.json -h /results/healthy_fastp.html
docker run --rm -v "%DATA_DIR%:/data" -v "%RESULTS_DIR%:/results" biocontainers/fastp:v0.20.1_cv1 fastp -i /data/disease_sample.fastq -o /data/disease_trimmed.fastq -j /results/disease_fastp.json -h /results/disease_fastp.html

echo Running FastQC on trimmed data...
docker run --rm -v "%DATA_DIR%:/data" -v "%RESULTS_DIR%:/results" staphb/fastqc fastqc /data/healthy_trimmed.fastq /data/disease_trimmed.fastq -o /results

echo Running MultiQC to aggregate reports...
docker run --rm -v "%RESULTS_DIR%:/results" ewels/multiqc multiqc /results -o /results

echo Pipeline completed.
