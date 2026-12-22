"""Rigorous local boxes, not a cover of [0.7,1.3]. Python 3.12."""

from npc2_certify import Q, proof


def run():
    radius = Q(1, 10**11)
    counts = []
    unresolved = []
    for j in range(70, 131):
        c = Q(j, 100)
        box = (max(c - radius, Q(7, 10)), min(c + radius, Q(13, 10)))
        w = proof(Q(3, 1000), [box] * 2000, radius)
        if w is None:
            unresolved.append(j)
            continue
        count = sum(w[1])
        counts.append(count)
        print(j, count, sum(w[1][:-1]), flush=True)
    print("unresolved centers x100:", unresolved)
    print(
        "verified, min M, max M, over budget:",
        len(counts),
        min(counts),
        max(counts),
        sum(x > 1777 for x in counts),
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    run()
