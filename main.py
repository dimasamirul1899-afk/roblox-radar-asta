"""Deterministic offline breakout radar using numeric snapshot evidence only."""
import json
import math
import os
from pathlib import Path
from statistics import mean, median

# Fitted on the public practice outcomes; rounded for readability.
# Recent traffic, growth, favorites, session, residual, jump, drift, visits.
WEIGHTS = (1, 20.9, 9.7, 0.4, -0.6, -2.5, 1.6, 2.6)
PICK_THRESHOLD = 10.04
QUIET_DRIFT = -0.014


def slope(values):
    logs = [math.log1p(v) for v in values]
    center = (len(logs) - 1) / 2
    return sum((i - center) * v for i, v in enumerate(logs)) / max(
        1, sum((i - center) ** 2 for i in range(len(logs))))


def platform(games):
    established = [g for g in games if g['days_since_release'] >= 14]
    return median(slope(g['daily_visits']) for g in established) if established else 0


def features(game, drift):
    history = game['daily_visits'][-min(14, game['days_since_release']):]
    size = len(history)
    logs = [math.log1p(v) for v in history]
    recent = sum(history[-3:]) / min(3, size)
    trend = slope(history)
    center = mean(logs)
    residual = math.sqrt(sum(
        (v - center - trend * (i - (size - 1) / 2)) ** 2
        for i, v in enumerate(logs)) / size)
    jump = max([0] + [logs[i] - logs[i - 1] for i in range(1, size)])
    # A few launch days cannot reliably distinguish noise from lasting growth.
    trust = max(0, min(1, (size - 4) / 6))
    trend = trust * trend + (1 - trust) * (0.07 + drift)
    return (
        math.log1p(recent), trend,
        game['favorites'] / max(1, game['visits']),
        min(35, game['avg_session_min']) / 20,
        residual, max(0, jump - 0.6), drift, game['visits'] / 100000,
    )


def predict(snapshot):
    games = snapshot['games']
    drift = platform(games)
    if drift <= QUIET_DRIFT:
        return []
    ranked = []
    for game in games:
        if game['visits'] >= 25000:
            continue
        evidence = features(game, drift)
        score = sum(w * v for w, v in zip(WEIGHTS, evidence))
        if score > PICK_THRESHOLD:
            ranked.append((score, game['id']))
    # Stable sorting preserves input order when numeric evidence is identical.
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [game_id for _, game_id in ranked[:10]]


def main():
    input_dir = Path(os.environ.get('MAKEFUN_INPUT_DIR', '/input'))
    output_dir = Path(os.environ.get('MAKEFUN_OUTPUT_DIR', '/output'))
    output_dir.mkdir(exist_ok=True)
    for source in sorted(input_dir.glob('*.in')):
        snapshot = json.loads(source.read_text(encoding='utf-8'))
        answer = {'ranked': predict(snapshot)}
        target = output_dir / (source.stem + '.out')
        target.write_text(json.dumps(answer, separators=(',', ':')) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
