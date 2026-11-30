from gwf import AnonymousTarget
from gwf.executors import Conda

conda_env = Conda("seqkitEnv")

## Templates for the bottleneck exercise.
# workflow.py (made with gwf-builder) applies them to the files.

def split(infile, parts, outdir):
    inputs  = [infile]
    outputs = [f"{outdir}/part{number:>03}.fq" for number in range(1, parts + 1)]
    options = {"cores": 1, "memory": "4g", "walltime": "01:00:00"}
    spec = f"""
    seqkit split2 -O {outdir} --by-part {parts} --by-part-prefix part {infile}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec, executor=conda_env)


def filter_reads(infile, outfile, min_len):
    inputs  = [infile]
    outputs = [outfile]
    options = {"cores": 1, "memory": "1g", "walltime": "00:30:00"}
    spec = f"""
    mkdir -p $(dirname {outfile})
    seqkit seq -m {min_len} {infile} > {outfile}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec, executor=conda_env)


def table(infile, outfile):
    inputs  = [infile]
    outputs = [outfile]
    options = {"cores": 1, "memory": "1g", "walltime": "00:30:00"}
    spec = f"""
    mkdir -p $(dirname {outfile})
    seqkit fx2tab -H -n -l -g {infile} > {outfile}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec, executor=conda_env)


def stats(infile, outfile):
    inputs  = [infile]
    outputs = [outfile]
    options = {"cores": 1, "memory": "1g", "walltime": "00:30:00"}
    spec = f"""
    mkdir -p $(dirname {outfile})
    seqkit stats -T -a {infile} > {outfile}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec, executor=conda_env)


def merge_tables(infiles, outfile):
    """Concatenate tables that all have the same header line, keeping one header."""
    inputs  = infiles
    outputs = [outfile]
    options = {"cores": 1, "memory": "1g", "walltime": "00:30:00"}
    spec = f"""
    (head -n 1 {infiles[0]}; tail -q -n +2 {' '.join(infiles)}) > {outfile}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec)


def gc_histogram(infile, outfile):
    """Number of reads per GC% (rounded), from a table with columns name, length, GC."""
    inputs  = [infile]
    outputs = [outfile]
    options = {"cores": 1, "memory": "1g", "walltime": "01:00:00"}
    spec = f"""
    export LC_ALL=C
    {{
        read -r header
        while IFS=$'\\t' read -r name length gc; do
            bin=$(printf "%.0f" "$gc")
            count[$bin]=$(( ${{count[$bin]:-0}} + 1 ))
        done
        for bin in "${{!count[@]}}"; do
            printf "%s\\t%s\\n" "$bin" "${{count[$bin]}}"
        done
    }} < {infile} > {outfile}
    """
    return AnonymousTarget(inputs=inputs, outputs=outputs, options=options, spec=spec)
