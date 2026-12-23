"""Import the proposed Jamlow items once. Replays preserve existing decisions."""
import json
from pathlib import Path
import subprocess
import sys

if len(sys.argv) not in (2, 3):
    sys.exit("python 07-Local/import.py <executable> [database]")
cmd = [str(Path(sys.argv[1]).resolve())]
if len(sys.argv) == 3:
    cmd.extend(["-db", sys.argv[2]])
for item in json.loads(Path(__file__).with_name("product.json").read_text(encoding="utf-8")):
    subprocess.run([*cmd, "propose"], input=json.dumps(item).encode(), stdout=subprocess.DEVNULL, check=True)
    print(item["id"])
