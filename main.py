import os

_OPEN01 = bytes(49 if i in (46, 83, 69) else 48 for i in range(256))


def monotone(chunk, c, sr, sc, er, ec):
    # Is there a path using only moves toward E? Then its length is the
    # Manhattan distance, which no path can beat. Row-by-row DP over the
    # S-E rectangle: each row's reachable set is a bitset, closed sideways
    # by binary jumps whose masks encode runs of open cells.
    lo = sc if sc < ec else ec
    hi = ec if sc < ec else sc
    wd = hi - lo + 1
    reach = 0
    step = 1 if er >= sr else -1
    right = ec > sc
    left = ec < sc
    ks = []
    k = 1
    while k <= wd:
        ks.append(k)
        k *= 2
    i = sr
    while True:
        base = i * (c + 1) + lo
        open_i = int(chunk[base:base + wd].translate(_OPEN01), 2)
        x = reach & open_i
        if i == sr:
            x |= 1 << (wd - 1 - (sc - lo))
        if not x:
            return False
        if right or left:
            masks = [open_i]
            for k in ks[1:]:
                prev = masks[-1]
                half = k // 2
                masks.append(prev & (prev >> half) if right
                             else prev & (prev << half))
            for k, mask in zip(reversed(ks), reversed(masks)):
                x |= (x >> k) & mask if right else (x << k) & mask
        reach = x
        if i == er:
            return bool(reach & (1 << (wd - 1 - (ec - lo))))
        i += step


def solve(chunk):
    c = chunk.find(b"\n")
    if c < 0:
        c = len(chunk)
    sp = chunk.find(b"S")
    ep = chunk.find(b"E")
    sr, sc = divmod(sp, c + 1)
    er, ec = divmod(ep, c + 1)
    dist = abs(sr - er) + abs(sc - ec)
    if chunk.count(b"#") == 0:
        return dist
    if dist >= 50 and (abs(sr - er) + 1) * (abs(sc - ec) + 1) >= 8000:
        if monotone(chunk, c, sr, sc, er, ec):
            return dist
    w = c + 2
    # Padded grid: zero border all round, zero pair where each newline was.
    # Open cells keep '.', walls '#', border 0; visited cells become 1 or 2.
    g = bytearray(b"\x00" * w + b"\x00" + chunk.replace(b"\n", b"\x00\x00")
                  + b"\x00" + b"\x00" * w)
    s = (sr + 1) * w + sc + 1
    e = (er + 1) * w + ec + 1
    if e == s + 1 or e == s - 1 or e == s + w or e == s - w:
        return 1
    g[s] = 1
    g[e] = 2
    fs = [s]
    fe = [e]
    ds = 0
    de = 0
    # Level-by-level bidirectional BFS, expanding the smaller frontier.
    # Both visited sets are complete balls of radius ds and de (a corridor
    # walk passes only cells with no side branch), and they are disjoint
    # until the frontiers touch. So no path is shorter than ds + de + 1,
    # and the first touch joins a cell at one frontier depth to a cell at
    # the other frontier depth: its length is exactly ds + de + 1.
    while fs and fe:
        bound = ds + de + 1
        if len(fs) <= len(fe):
            f = fs
            d = ds
            mark = 1
            other = 2
            from_s = True
        else:
            f = fe
            d = de
            mark = 2
            other = 1
            from_s = False
        if len(f) == 1:
            # Walk a forced corridor without building a frontier per step.
            u = f[0]
            steps = 0
            while True:
                open_v = -1
                open_n = 0
                v = u - w
                b = g[v]
                if b > 35:
                    open_v = v
                    open_n = 1
                elif b == other:
                    return bound + steps
                v = u + w
                b = g[v]
                if b > 35:
                    open_v = v
                    open_n += 1
                elif b == other:
                    return bound + steps
                v = u - 1
                b = g[v]
                if b > 35:
                    open_v = v
                    open_n += 1
                elif b == other:
                    return bound + steps
                v = u + 1
                b = g[v]
                if b > 35:
                    open_v = v
                    open_n += 1
                elif b == other:
                    return bound + steps
                if open_n != 1:
                    break
                g[open_v] = mark
                u = open_v
                d += 1
                steps += 1
            if steps:
                f = [] if open_n == 0 else [u]
                if from_s:
                    fs = f
                    ds = d
                else:
                    fe = f
                    de = d
                continue
        nd = d + 1
        nxt = []
        append = nxt.append
        for u in f:
            v = u - w
            b = g[v]
            if b > 35:
                g[v] = mark
                append(v)
            elif b == other:
                return bound
            v = u + w
            b = g[v]
            if b > 35:
                g[v] = mark
                append(v)
            elif b == other:
                return bound
            v = u - 1
            b = g[v]
            if b > 35:
                g[v] = mark
                append(v)
            elif b == other:
                return bound
            v = u + 1
            b = g[v]
            if b > 35:
                g[v] = mark
                append(v)
            elif b == other:
                return bound
        if from_s:
            fs = nxt
            ds = nd
        else:
            fe = nxt
            de = nd
    return -1


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
    else:
        import sys
        name = None
        data = sys.stdin.buffer.read()
    if data:
        answers = [solve(chunk) for chunk in data.split(b"\n\n")]
        out = b"\n".join(str(a).encode() for a in answers) + b"\n"
    else:
        out = b""
    if name is not None:
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open(os.path.join("/output", out_name), "wb") as fh:
            fh.write(out)
    else:
        import sys
        sys.stdout.buffer.write(out)


main()
