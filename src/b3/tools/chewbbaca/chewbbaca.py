import logging

from b3.constants import PIXI_ENV_BASE_PATH
from b3.jobs import app
from b3.utils import get_absolute_path, get_pixi_toml_file, get_platform, run_cmd, run_in_docker, run_in_conda, run_in_pixi, deploy_pixi_env
from pathlib import Path
import csv
from typing import Annotated
import typer
from b3.models import ChewbbacaResult
import json
import sys
import shutil


DOCKER_CONTAINER = "chewbbaca"
PIXI_ENV_NAME = "ssi-chewbbaca"
CONDA_ENV_NAME = "ssi-chewbbaca"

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
    execution_mode: Annotated[str, "Execution mode: 'docker', 'conda', or 'pixi'"] = "pixi"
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
    if execution_mode == "docker":
        raise NotImplementedError("Running chewBBACA inside Docker is not yet implemented.")
        # cmd = run_in_docker(cmd, DOCKER_CONTAINER)
    elif execution_mode == "conda":
        run_in_conda(cmd, CONDA_ENV_NAME)
        version = run_in_conda(version_cmd, CONDA_ENV_NAME).stdout.strip().split()[-1]
    elif execution_mode == "pixi":
        run_in_pixi(cmd, PIXI_ENV_NAME)
        version = run_in_pixi(version_cmd, PIXI_ENV_NAME).stdout.strip().split()[-1]
    else:
        raise ValueError(f"Unsupported execution mode: {execution_mode}")
        
    schema = schema_dir.name
    result = parse_chewbbaca_result(output_dir, version, schema)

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




@app.command("deploy-chewbbaca-pixi-env", help="Deploy the Pixi environment for chewBBACA.")
def deploy_chewbbaca_pixi_env(
    pixi_env_base_path: Path = PIXI_ENV_BASE_PATH
):
    """Deploy the Pixi environment for chewBBACA."""
    toml_file = get_pixi_toml_file(Path(__file__).parent)
    additional_commands = [
        ["install-fork"]
    ]
    return deploy_pixi_env(PIXI_ENV_NAME, toml_file=toml_file, pixi_env_base_path=pixi_env_base_path, additional_commands=additional_commands)