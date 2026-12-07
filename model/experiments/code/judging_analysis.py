"""Agreement statistics for the judging and the explanation study."""


def kappa(a, b, labels):
    """Cohen's kappa for two aligned label lists."""
    a, b = list(a), list(b)
    n = len(a)
    if n == 0:
        return float("nan")
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")
