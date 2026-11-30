"""Split a fastq file in 10 chunks, tabulate each chunk, combine the tables.

The templates (split, table, combine) are in templates.py.
Each "# Target:" section below applies a template to the files of this workflow.
"""

from gwf import Workflow

from templates import split, table, combine


# split numbers the chunks 001, 002, ..., 010
chunks = ["001", "002", "003", "004", "005", "006", "007", "008", "009", "010"]

gwf = Workflow(defaults={"cores": 1, "memory": "4g", "walltime": "01:00:00"})


# Target: split
template = split(infile="data.fq", parts=10)
gwf.target_from_template("split", template)


# Target: table
for index, chunk in enumerate(chunks):
    template = table(infile=f"gwf_splitted/part{chunk}.fq")
    gwf.target_from_template(f"table_{index}", template)


# Target: combine
template = combine(infiles=[f"gwf_splitted/part{chunk}.fq.fx2tab.tsv" for chunk in chunks], outfile="gwf_combined.fx2tab.tsv")
gwf.target_from_template("combine", template)
