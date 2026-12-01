"""Compare mouth render lag using saved targets; never opens/displays camera images.

The old response is evaluated with a stationary head (6/s), isolating the
accidental head/mouth coupling. Targets are already filtered observations, not
ground-truth lips. This does not measure camera/model or input-filter latency.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

CHANNELS = ('mouth', 'mouthWidth', 'mouthRound', 'mouthSmile',
            'mouthLeftCorner', 'mouthRightCorner', 'mouthBow', 'mouthShift')


def evaluate(path, fps=60):
    rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
    times = np.cumsum([float(row['dt']) for row in rows])
    outputs = {name: np.zeros(8) for name in ('old_stationary_head', 'independent_mouth')}
    traces = {name: [] for name in outputs}
    targets, observed = [], []
    index = 0
    for now in np.arange(times[0], times[-1] + 1e-8, 1/fps):
        while index+1 < len(rows) and times[index+1] <= now + 1e-8:
            index += 1
        packet = rows[index]['packet']
        valid = bool(packet.get('tracked') and packet.get('faceTracked'))
        mask = np.array([valid]*4 + [valid and bool(packet.get('mouthContourTracked'))]*4)
        target = np.array([packet.get(key, 0.) for key in CHANNELS])
        target = np.clip(target, [0, -1, 0, 0, -1, -1, 0, -1], 1)
        for name, rate in (('old_stationary_head', 6), ('independent_mouth', 45)):
            state = outputs[name]
            state[mask] += (target[mask]-state[mask]) * (1-math.exp(-rate/fps))
            traces[name].append(state.copy())
        targets.append(target)
        observed.append(mask)
    target, mask = np.array(targets), np.array(observed)
    result = {}
    for name, trace in traces.items():
        trace = np.array(trace)
        channels = {}
        for j, channel in enumerate(CHANNELS):
            error = np.abs(trace[:, j]-target[:, j])[mask[:, j]]
            candidates = []
            for lag in range(fps//2+1):
                paired = mask[lag:, j] & mask[:len(mask)-lag, j]
                if paired.any():
                    candidates.append((float(np.mean(np.abs(trace[lag:, j]-target[:len(mask)-lag, j])[paired])), lag))
            best = min(candidates) if candidates else (None, 0)
            channels[channel] = dict(valid_frames=int(mask[:, j].sum()),
                mean_target_error=float(error.mean()) if len(error) else None,
                p95_target_error=float(np.percentile(error, 95)) if len(error) else None,
                best_alignment_lag_ms=1000*best[1]/fps)
        result[name] = channels
    return dict(source=str(path.resolve()), source_frames=len(rows), render_fps=fps,
                scope=__doc__, step_90_percent_ms=dict(old_stationary_head=1000*math.log(10)/6,
                independent_mouth=1000*math.log(10)/45), results=result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('replay', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(args.replay)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))
