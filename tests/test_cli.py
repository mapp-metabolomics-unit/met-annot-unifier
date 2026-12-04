import os
import subprocess
import sys

import pandas as pd
import pytest
from click.testing import CliRunner

from met_annot_unifier.cli import cli  # Replace with your actual import


def test_cli_align_vertically(tmp_path):
    runner = CliRunner()

    # Test with valid arguments
    result = runner.invoke(
        cli,
        [
            "align-vertically",
            "--gnps-file",
            "tests/data/gnps_output_example_sub.tsv",
            "--sirius-file",
            "tests/data/sirius_output_example_sub.tsv",
            "--isdb-file",
            "tests/data/isdb_output_example_sub.tsv",
            "--output",
            str(tmp_path / "aligned.tsv"),
        ],
    )
    print(result.output)

    # Check if the CLI ran successfully (exit code 0)
    assert result.exit_code == 0
    # Optional: Check specific output message or behavior
    # assert 'Some specific success message' in result.output

    # Test handling of invalid arguments or files
    result_invalid = runner.invoke(
        cli,
        [
            "align-vertically",
            "--gnps-file",
            "nonexistent_file.tsv",
            "--sirius-file",
            "tests/data/sirius_output_example_sub.tsv",
            "--isdb-file",
            "tests/data/isdb_output_example_sub.tsv",
            "--output",
            str(tmp_path / "aligned.tsv"),
        ],
    )

    # Check for correct handling of errors (non-zero exit code)
    assert result_invalid.exit_code != 0
    # Optional: Check specific error message
    # assert 'Error message for invalid file' in result_invalid.output

    # Additional tests for other command line arguments or error cases


def test_cli_align_horizontally(tmp_path):
    runner = CliRunner()

    # Test with valid arguments
    result = runner.invoke(
        cli,
        [
            "align-horizontally",
            "--gnps-file",
            "tests/data/gnps_output_example_sub.tsv",
            "--sirius-file",
            "tests/data/sirius_output_example_sub.tsv",
            "--isdb-file",
            "tests/data/isdb_output_example_sub.tsv",
            "--output",
            str(tmp_path / "aligned.tsv"),
        ],
    )
    print(result.output)

    # Check if the CLI ran successfully (exit code 0)
    assert result.exit_code == 0
    # Optional: Check specific output message or behavior
    # assert 'Some specific success message' in result.output

    # Test handling of invalid arguments or files
    result_invalid = runner.invoke(
        cli,
        [
            "align-horizontally",
            "--gnps-file",
            "nonexistent_file.tsv",
            "--sirius-file",
            "tests/data/sirius_output_example_sub.tsv",
            "--isdb-file",
            "tests/data/isdb_output_example_sub.tsv",
            "--output",
            str(tmp_path / "aligned.tsv"),
        ],
    )

    # Check for correct handling of errors (non-zero exit code)
    assert result_invalid.exit_code != 0
    # Optional: Check specific error message
    # assert 'Error message for invalid file' in result_invalid.output

    # Additional tests for other command line arguments or error cases


def test_horizontal_output_counts_network_only_feature(tmp_path):
    isdb = tmp_path / "isdb.tsv"
    network = tmp_path / "nodes.tsv"
    output = tmp_path / "aligned.tsv"
    isdb.write_text("feature_id\tshort_inchikey\n1\tRSXQUXVNTVPOEE\n")
    network.write_text("cluster index\n1\n2\n")

    result = CliRunner().invoke(
        cli, ["align-horizontally", "--isdb-file", str(isdb), "--gnps-mn-file", str(network), "--output", str(output)]
    )
    assert result.exit_code == 0, result.exception
    rows = pd.read_csv(output, sep="\t", keep_default_na=False).set_index("feature_id")
    assert rows["sources_IK2D"].to_dict() == {1: "isdb", 2: ""}
    assert rows["sources_number_IK2D"].to_dict() == {1: 1, 2: 0}


def test_horizontal_output_joins_canopus_and_network_annotations(tmp_path):
    canopus = tmp_path / "canopus.tsv"
    canopus.write_text("mappingFeatureId\tNPC#class\nsample_58\tTryptamines\n")
    network = tmp_path / "network.tsv"
    network.write_text("cluster index\tcomponentindex\n58\t42\n")
    with pd.option_context("display.max_columns", None):
        result = CliRunner().invoke(
            cli, ["align-horizontally", "--canopus-file", str(canopus), "--gnps-mn-file", str(network)]
        )
    assert result.exit_code == 0, result.exception
    assert "gnps_mn_componentindex" in result.output
    assert "Tryptamines" in result.output
    assert "42" in result.output


@pytest.mark.parametrize("command", ["align-vertically", "align-horizontally"])
def test_alignment_reports_intermediate_progress_only_on_stderr(command, tmp_path):
    terminal = pytest.importorskip("pty")
    reader, writer = terminal.openpty()
    with os.fdopen(reader, "rb", buffering=0) as display, os.fdopen(writer, "wb") as screen:
        os.set_blocking(display.fileno(), False)
        result = subprocess.run(  # noqa: S603
            [
                sys.executable,
                "-m",
                "met_annot_unifier.cli",
                command,
                "--gnps-file",
                "tests/data/gnps_output_example_sub.tsv",
                "--output",
                str(tmp_path / "aligned.tsv"),
            ],
            stdout=subprocess.PIPE,
            stderr=screen,
            timeout=20,
            check=True,
        )
        progress = display.read() or b""

    assert b"Unifying" in progress
    assert b"100%" in progress
    assert any(0 < int(field.rstrip(b"%")) < 100 for field in progress.split() if field.endswith(b"%"))
    assert b"Unifying" not in result.stdout
    assert (tmp_path / "aligned.tsv").read_text().startswith("feature_id\t")


# Run the tests
if __name__ == "__main__":
    pytest.main()
