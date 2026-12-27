"""Produce a structurally valid capture with one wrong, ungrouped clock."""
import json
import math
import sys

changed = False
with open(sys.argv[1]) as source:
    for line in source:
        if not changed:
            row = json.loads(line)
            for raw in row["candidate"]["result"]["raw"]:
                if raw[-1] == "Weak":
                    raw[4] = math.nextafter(raw[4], math.inf)
                    line = json.dumps(row) + "\n"
                    changed = True
                    break
        sys.stdout.write(line)
if not changed:
    raise ValueError("no weak detection")
