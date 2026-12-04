from b3.jobs import app
from b3.utils import get_absolute_path, run_in_docker, run_in_conda
from pathlib import Path
import csv
from typing import Annotated
import typer
from b3.models import ChewbbacaResult
import json
import sys

DOCKER_CONTAINER = "chewbbaca"
CONDA_ENV_NAME = "/Users/b508086/miniforge3/envs/ssi-chewbbaca"

def parse_chewbbaca_result(output_dir: Path, version: str, schema: str) -> ChewbbacaResult:
    results_alleles_path = output_dir / "results_alleles.tsv"


    with open(str(results_alleles_path), "r") as f:
        reader =  csv.DictReader(f, delimiter="\t")
        for row in reader:
            pass
    
    return ChewbbacaResult(
        software_version=version,
        schema=schema,
        input_dir=str(output_dir.parent),
        output_dir=str(output_dir),
        threads=1,
        allele_calls=list(row.values())[1:]
    )

@app.command(
    "chewbbaca",
    help="Run chewBBACA on the input FASTQ file and save results to the output JSON file.",
    no_args_is_help=True
)
def job_chewbbaca(
    input_dir: Annotated[Path, "Input directory containing FASTA files"],
    output_dir: Annotated[Path, "Output directory for chewBBACA results"],
    schema_dir: Annotated[Path, "Path to the chewBBACA schema directory"],
    threads: Annotated[int, "Number of threads to use"] = 1,
    docker: Annotated[bool, "Whether to run chewBBACA inside a Docker container"] = False,
    conda: Annotated[bool, "Whether to run chewBBACA inside a Conda environment"] = False,
):

    # chewBBACA.py  AlleleCall --schema-directory schemas/test_listeria  --output-directory out4 --input-files test_data
    cmd = [
        "chewBBACA.py",
        "AlleleCall",
        "--schema-directory", str(schema_dir),
        "--output-directory", str(output_dir),
        "--input-files", str(input_dir),
        "--cpu", str(threads)
    ]
    version_cmd = [
        "chewBBACA.py", "--version"
    ]
    if docker:
        raise NotImplementedError("Running chewBBACA inside Docker is not yet implemented.")
        # cmd = run_in_docker(cmd, DOCKER_CONTAINER)
    if conda:
        run_in_conda(cmd, CONDA_ENV_NAME)
        version = run_in_conda(version_cmd, CONDA_ENV_NAME).stdout.strip().split()[-1]
        
    schema = schema_dir.name
    result = parse_chewbbaca_result(output_dir, version, schema)
    typer.echo(f"chewBBACA result parsed successfully: {result}")
    return result





def get_available_schemas(schema_base_dir: Path):
    """Return a list of available chewBBACA schemas in the given base directory."""
    if not schema_base_dir.exists() or not schema_base_dir.is_dir():
        raise ValueError(f"Schema base directory '{schema_base_dir}' does not exist or is not a directory.")
    dbs = []
    for d in schema_base_dir.iterdir():
        config = d / "config.json"
        if config.exists():
            config_data = json.load(open(config))
            dbs.append({
                "name": d.name,
                "species": config_data['species']
            })
    return dbs

@app.command("chewbbaca-list-schemas", help="List available chewBBACA schemas in the given base directory.")
def list_available_schemas(schema_base_dir: Path):
    """Print a list of available chewBBACA schemas in the given base directory."""
    schemas = get_available_schemas(schema_base_dir)
    if not schemas:
        return

    for schema in schemas:
        schema_full_path = schema_base_dir / schema['name']
        schema_full_path = schema_full_path.absolute()
        sys.stdout.write(f"{schema['species']}\t{schema['name']}\t{schema_full_path}\n")