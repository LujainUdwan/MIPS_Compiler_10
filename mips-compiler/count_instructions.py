"""Count the instructions in .asm files (the metric shared by the group).

Labels, directives, comments and blank lines are not counted.

    python count_instructions.py baseline.asm optimized.asm
"""
import sys


def count(path):
    total = 0
    with open(path) as f:
        for line in f:
            line = line.split("#")[0].strip()
            if line and not line.startswith(".") and not line.endswith(":") and ": ." not in line:
                total += 1
    return total


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python count_instructions.py baseline.asm [optimized.asm ...]")
    baseline = count(sys.argv[1])
    print(f"{sys.argv[1]}: {baseline}")
    for path in sys.argv[2:]:
        optimized = count(path)
        reduction = (baseline - optimized) / baseline * 100
        print(f"{path}: {optimized} ({reduction:.1f}% fewer)")
