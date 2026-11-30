from gwf import Workflow
from templates import split, table, combine, filter_reads, qc

gwf = Workflow( )

## Workflow templates
# A target template (templates.py) describes ONE step.
# A workflow template is a python function that applies several
# target templates to the workflow `gwf`, connecting their files.
# `name` is put in front of every target name, and `outdir` in front
# of every file, so a workflow template can be used many times.

def gc_content_workflow(gwf, name, infile, parts, outdir):
    """split -> table (one per part) -> combine: length and GC content of every read."""
    T_split = gwf.target_from_template(f"{name}_split",
                                       split(infile=infile, parts=parts, outdir=f"{outdir}/parts"))
    tables = []
    for i, part in enumerate(T_split.outputs):
        T_table = gwf.target_from_template(f"{name}_table_{i}", table(infile=part))
        tables.append(T_table.outputs[0])
    gwf.target_from_template(f"{name}_combine",
                             combine(infiles=tables, outfile=f"{outdir}/gc_table.tsv"))


def quality_workflow(gwf, name, infile, parts, min_len, outdir):
    """split -> filter_reads (one per part) -> qc: QC report of the reads longer than min_len."""
    T_split = gwf.target_from_template(f"{name}_split",
                                       split(infile=infile, parts=parts, outdir=f"{outdir}/parts"))
    filtered = []
    for i, part in enumerate(T_split.outputs):
        T_filter = gwf.target_from_template(f"{name}_filter_{i}",
                                            filter_reads(infile=part,
                                                         outfile=f"{outdir}/filtered/part{i+1:>03}.fq",
                                                         min_len=min_len))
        filtered.append(T_filter.outputs[0])
    gwf.target_from_template(f"{name}_qc", qc(infiles=filtered, outdir=f"{outdir}/reports"))


## Apply the workflow templates
# Two different analyses of the same data, each with its own settings.

gc_content_workflow(gwf, name="gc", infile="data.fq", parts=10, outdir="results_gc")

quality_workflow(gwf, name="quality", infile="data.fq", parts=4, min_len=80, outdir="results_quality")
