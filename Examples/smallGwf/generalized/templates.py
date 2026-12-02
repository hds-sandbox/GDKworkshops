from gwf import AnonymousTarget
from gwf.executors import Conda

conda_env = Conda("seqkitEnv")
qc_env = Conda("qcEnv")

## Target templates from exercise III, generalized:
# no folder names are written inside the templates anymore,
# they are arguments. Now the same template can be used
# many times in one workflow without output files clashing.

def split(infile, parts, outdir):
    inputs  = [infile]
    outputs = [f"{outdir}/part{number:>03}.fq" for number in range(1, parts + 1)]
    options = {"cores": 1, "memory": "4g", "walltime": "01:00:00"}
    spec = f"""
    seqkit split2 -O {outdir} --by-part {parts} --by-part-prefix part {infile}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec, executor=conda_env)


def table(infile):
    inputs  = [infile]
    outputs = [f"{infile}.fx2tab.tsv"]
    options = {"cores": 1, "memory": "1g", "walltime": "00:30:00"}
    spec = f"""
    seqkit fx2tab -n -l -C A -C C -C G -C T -C N -g -G -s {infile} >{outputs[0]}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec, executor=conda_env)


def combine(infiles, outfile):
    inputs  = infiles
    outputs = [outfile]
    options = {"cores": 1, "memory": "1g", "walltime": "00:30:00"}
    spec = f"""
    cat {' '.join(infiles)} > {outfile}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec)


def filter_reads(infile, outfile, min_len):
    inputs  = [infile]
    outputs = [outfile]
    options = {"cores": 1, "memory": "1g", "walltime": "00:30:00"}
    spec = f"""
    mkdir -p $(dirname {outfile})
    seqkit seq -m {min_len} {infile} > {outfile}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec, executor=conda_env)


def qc(infiles, outdir):
    inputs  = infiles
    outputs = [f"{outdir}/multiqc_report.html"]
    options = {"cores": 1, "memory": "2g", "walltime": "01:00:00"}
    spec = f"""
    mkdir -p {outdir}
    fastqc --outdir {outdir} {' '.join(infiles)}
    multiqc -f -o {outdir} {outdir}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec, executor=qc_env)
