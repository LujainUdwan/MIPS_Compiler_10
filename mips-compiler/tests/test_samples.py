"""Checks samples/sampleN.txt against the saved baseline output.

The MARS tests run only when MARS_JAR holds the path of the MARS jar file
(java must be on the PATH).
"""
import os
import subprocess
from pathlib import Path

import pytest

from codegen_expr import generate
from lexer import tokenize
from parser import parse
from semantic import check

SAMPLES = Path(__file__).parent.parent / "samples"
MARS_JAR = os.environ.get("MARS_JAR")

# Worked out by hand from the source programs, one number per print.
EXPECTED = {
    1: [14, 20, 5, -50, 9],
    2: [1, 0, 1, 0, 0, 1, 30],
    3: [11, 16, 9],
    4: [8, 3, 8, 0, 110, 2],
    5: [-1, 0, 1],
    6: [7, 0, 10, 3],
    7: [25, 26, 32, 121, 78],
    8: [25, 9, 16, 8, 50, 50, 142],
    9: [114, 3, 1],
    10: [1234, 1439, 19, 55, 0, 1, 12],
    11: [86400, -7, -2147483648, 21, 130, 201],
    12: [37000, 13, 12, 100, 1],
}


def test_every_sample_has_an_expected_result():
    sources = {path.stem for path in SAMPLES.glob("sample*.txt")}

    assert sources == {f"sample{number}" for number in EXPECTED}


@pytest.mark.parametrize("number", EXPECTED)
def test_output_file_is_up_to_date(number):
    source = (SAMPLES / f"sample{number}.txt").read_text()
    saved = (SAMPLES / f"sample{number}_output.asm").read_text()

    assert generate(check(parse(tokenize(source)))) == saved


@pytest.mark.skipif(not MARS_JAR, reason="MARS_JAR is not set")
@pytest.mark.parametrize("number", EXPECTED)
def test_sample_prints_the_expected_values_in_mars(number):
    asm_file = SAMPLES / f"sample{number}_output.asm"
    # nc: no copyright line, sm: start at main, ae/se: exit code on an error,
    # 100000: stop an endless loop.
    result = subprocess.run(
        ["java", "-jar", MARS_JAR, "nc", "sm", "ae2", "se3", "100000", str(asm_file)],
        capture_output=True, text=True,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert [int(value) for value in result.stdout.split()] == EXPECTED[number]
