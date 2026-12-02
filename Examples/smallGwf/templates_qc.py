from gwf import AnonymousTarget
from gwf.executors import Conda
from gwf.executors import Singularity

#The conda env you want to use.
#You can also give a path to the environment

conda_env = Conda("seqkitEnv")
sing = Singularity("./seqkit_2.10.0")
qc_env = Conda("qcEnv")

## Templates
# the generic structure of each block of your pipeline.
# workflow.py (made with gwf-builder) applies them to the
# explicit files of the workflow.

def split(infile, parts):
    inputs  = [infile]
    outputs = [f"gwf_splitted/part{number:>03}.fq" for number in range(1, parts + 1)]
    options = {"cores": 1, "memory": "4g", "walltime": "05:00:00"}
    spec = f"""
    seqkit split2 -O gwf_splitted --by-part {parts} --by-part-prefix part {infile}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec, executor=conda_env)


def table(infile):
    inputs  = [infile]
    outputs = [f"{infile}.fx2tab.tsv"]
    options = {"cores": 1, "memory": "1g", "walltime": "02:00:00"}
    spec = f"""
    seqkit fx2tab -n -l -C A -C C -C G -C T -C N -g -G -s {infile} >{outputs[0]}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec, executor=sing)


def combine(infiles, outfile):
    inputs  = infiles
    outputs = [outfile]
    options = {"cores": 1, "memory": "1g", "walltime": "01:00:00"}
    spec = f"""
    cat {' '.join(infiles)} > {outfile}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec)


def qc(data_folder, parts=10):
    inputs  = [f"{data_folder}/part{number:>03}.fq" for number in range(1, parts + 1)]
    outputs = ["reports/multiqc_report.html"]
    options = {"cores": 1, "memory": "1g", "walltime": "02:00:00"}
    spec = f"""
    mkdir -p reports
    fastqc --outdir reports {data_folder}/*.fq
    multiqc -o reports reports/
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec, executor=qc_env)
