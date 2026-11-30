"""gwf workflow made with gwf-builder.

Run it with gwf as usual. Edit it in the browser with `gwf-builder edit workflow.py`, or by hand:
the editor reads this file back as long as each target keeps the shape written here and
starts with its `# Target:` comment.
"""

from gwf import Workflow
from gwf_builder import measured

from templates import split, table, combine, qc


# Globals: use them as {name} in any target. A list in an input or output line
# (one that is not a parameter of the target) gives one file per value.
chunks = ["001", "002", "003", "004", "005", "006", "007", "008", "009", "010"]

gwf = Workflow(defaults={"cores": 1, "memory": "4g", "walltime": "01:00:00"})


# Target: split (editor position 40, 120)
template = split(infile="data.fq", parts=10)
template.spec = measured(template.spec)
gwf.target_from_template("split", template)


# Target: table (editor position 320, 120)
for index, chunk in enumerate(chunks):
    template = table(infile=f"gwf_splitted/part{chunk}.fq")
    template.spec = measured(template.spec)
    gwf.target_from_template(f"table_{index}", template)


# Target: combine (editor position 600, 120)
template = combine(infiles=[f"gwf_splitted/part{chunk}.fq.fx2tab.tsv" for chunk in chunks], outfile="gwf_combined.fx2tab.tsv")
template.spec = measured(template.spec)
gwf.target_from_template("combine", template)


# Target: qc (editor position 320, 300)
template = qc(data_folder="gwf_splitted")
template.spec = measured(template.spec)
gwf.target_from_template("qc", template)
