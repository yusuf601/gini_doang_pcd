"""Compare model predictions with the original experiment, outside the server."""
import csv
import resource
import sys
from pathlib import Path
from engine import load, predict

if __name__ == '__main__':
    data, reference = map(Path, sys.argv[1:])
    session = load()
    mismatches = correct = 0
    worst = 0
    with reference.open() as source:
        rows = list(csv.DictReader(source))
    for i, row in enumerate(rows, 1):
        with (data / row['sample_id']).open('rb') as image:
            result = predict(session, image)
        label = result['label']
        delta = abs(result['scores'][label] - float(row['confidence']))
        correct += label == row['label']
        mismatches += label != row['predicted_label']
        worst = max(worst, delta)
        if i == 1 or i % 25 == 0:
            print(i, 'correct', correct, 'mismatches', mismatches, 'max delta', worst,
                  'peak KiB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, flush=True)
    sys.exit(int(not rows or mismatches > 0 or worst > .001))
