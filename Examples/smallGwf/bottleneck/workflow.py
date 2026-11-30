"""gwf workflow made with gwf-builder.

Run it with gwf as usual. Edit it in the browser with `gwf-builder edit workflow.py`, or by hand:
the editor reads this file back as long as each target keeps the shape written here and
starts with its `# Target:` comment.
"""

from gwf import Workflow
from gwf_builder import measured

from templates import split, filter_reads, table, stats, merge_tables, gc_histogram


# Globals: use them as {name} in any target. A list in an input or output line
# (one that is not a parameter of the target) gives one file per value.
chunks = ["001", "002", "003", "004", "005", "006", "007", "008", "009", "010", "011", "012", "013", "014", "015", "016", "017", "018", "019", "020", "021", "022", "023", "024", "025", "026", "027", "028", "029", "030", "031", "032", "033", "034", "035", "036", "037", "038", "039", "040", "041", "042", "043", "044", "045", "046", "047", "048", "049", "050"]

gwf = Workflow(defaults={"cores": 1, "memory": "4g", "walltime": "01:00:00"})


# Target: split (editor position 40, 200)
template = split(infile="data.fq", parts=50, outdir="chunks")
template.spec = measured(template.spec)
gwf.target_from_template("split", template)


# Target: filter (editor position 300, 200)
for index, chunk in enumerate(chunks):
    template = filter_reads(infile=f"chunks/part{chunk}.fq", outfile=f"filtered/part{chunk}.fq", min_len=50)
    template.spec = measured(template.spec)
    gwf.target_from_template(f"filter_{index}", template)


# Target: table (editor position 560, 100)
for index, chunk in enumerate(chunks):
    template = table(infile=f"filtered/part{chunk}.fq", outfile=f"tables/part{chunk}.tsv")
    template.spec = measured(template.spec)
    gwf.target_from_template(f"table_{index}", template)


# Target: stats (editor position 560, 320)
for index, chunk in enumerate(chunks):
    template = stats(infile=f"filtered/part{chunk}.fq", outfile=f"stats/part{chunk}.tsv")
    template.spec = measured(template.spec)
    gwf.target_from_template(f"stats_{index}", template)


# Target: merge_tables (editor position 820, 100)
template = merge_tables(infiles=[f"tables/part{chunk}.tsv" for chunk in chunks], outfile="gc_table.tsv")
template.spec = measured(template.spec)
gwf.target_from_template("merge_tables", template)


# Target: merge_stats (editor position 820, 320)
template = merge_tables(infiles=[f"stats/part{chunk}.tsv" for chunk in chunks], outfile="stats.tsv")
template.spec = measured(template.spec)
gwf.target_from_template("merge_stats", template)


# Target: gc_histogram (editor position 1080, 100)
template = gc_histogram(infile="gc_table.tsv", outfile="gc_histogram.tsv")
template.spec = measured(template.spec)
gwf.target_from_template("gc_histogram", template)
