"""Extract two projection axes and count sign-flipped neighbors in the original plots."""
import base64
import json
import re
import struct
from pathlib import Path

static = Path(__file__).resolve().parents[1] / "static"
out = {"tasks": {}}


def frames_for(task, method):
    plot = static / "plots" / task / f"interactive_{method}.html"
    data = plot.read_text().rsplit("Plotly.addFrames(", 1)[1]
    return json.JSONDecoder().raw_decode(data[data.index("["):])[0]


def axis(encoded):
    assert encoded["dtype"] == "f4"
    return [round(v, 5) for v in struct.unpack("<1000f", base64.b64decode(encoded["bdata"]))]


for task in ("square", "gaussian", "identity", "sin"):
    result = out["tasks"][task] = {}
    for method in ("pca", "umap"):
        frames = frames_for(task, method)
        steps = [int(f["name"]) for f in frames]
        assert steps == out.setdefault("steps", steps) and steps[-1] == 3000
        final = frames[-1]["data"][0]
        result[method] = [axis(final[k]) for k in ("x", "y")]
        xs = [row[0] for row in final["customdata"]]
        assert xs == out.setdefault("xs", xs) and xs == [-x for x in xs[::-1]]
        # The training script formats neighbor labels with six significant digits.
        # All grid labels are unique, so no tolerance or binning is needed.
        labels = {f"{x:.6g}": j for j, x in enumerate(xs)}
        assert len(labels) == 1000
        counts = []
        for frame in frames:
            rows = frame["data"][0]["customdata"]
            assert [row[0] for row in rows] == xs
            hits = []
            for j, (_, _, _, text) in enumerate(rows):
                neighbors = [labels[x] for x in re.findall(r"x=([^ ]+) ", text)]
                assert len(set(neighbors)) == 5 and j not in neighbors
                hits.append(999-j in neighbors)
            counts.append(sum(hits))
        # Both original files contain neighbor lists from the full hidden state.
        assert counts == result.setdefault("counts", counts)
        assert hits == result.setdefault("hits", hits)
        if method == "pca":
            result["accuracy"] = [round(f["data"][0]["customdata"][0][2]*100, 1) for f in frames]
        print(task, method, len(steps), counts[-1], 'mutual pairs', sum(a and b for a,b in zip(hits[:500],hits[::-1])))
out["xs"] = [round(x, 6) for x in out["xs"]]
(static / "design" / "features.json").write_text(json.dumps(out, separators=(",", ":"))+"\n")
