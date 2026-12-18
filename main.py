import os
import sys

# Byte translation tables turning a padded grid into a '0'/'1' string that
# int(..., 2) reads as a bit mask (first cell = most significant bit).
_OPEN = bytes(48 if i == 35 else 49 for i in range(256))   # not '#' -> 1
_MARK_A = bytes(49 if i == 1 else 48 for i in range(256))
_MARK_B = bytes(49 if i == 2 else 48 for i in range(256))


def _bits_to_cells(mask, total):
    cells = []
    while mask:
        low = mask & -mask
        cells.append(total - low.bit_length())
        mask ^= low
    return cells


def _cells_to_bits(cells, total):
    ba = bytearray(b"0" * total)
    for i in cells:
        ba[i] = 49
    return int(bytes(ba), 2)


def solve_maze(rows):
    r_count = len(rows)
    c_count = len(rows[0])
    w = c_count + 2
    wall_row = b"#" * w
    parts = [wall_row]
    for row in rows:
        parts.append(b"#" + row + b"#")
    parts.append(wall_row)
    grid = bytearray(b"".join(parts))
    total = len(grid)
    start = grid.index(83)  # 'S'
    exit_ = grid.index(69)  # 'E'
    grid[start] = 1
    grid[exit_] = 2

    # A bitset level costs O(total/30) machine words whatever the frontier
    # size; a cell level costs O(frontier).  They cross near total/4096.
    thresh = total >> 12
    if thresh < 4:
        thresh = 4
    # Dense mazes (perfect mazes, walls over ~38%) have thin frontiers and
    # long paths: cell BFS.  Open ones have fat frontiers: bitset BFS.
    # Either mode can hand over to the other if the frontier proves it wrong.
    use_bits = total > 12000 and grid.count(35) * 100 < total * 38
    switches = 0

    front_a = [start]
    front_b = [exit_]
    dist_a = 0
    dist_b = 0
    mask_a = mask_b = vis_a = avail = open_mask = 0
    if use_bits:
        open_mask = int(bytes(grid).translate(_OPEN), 2)
        mask_a = 1 << (total - 1 - start)
        mask_b = 1 << (total - 1 - exit_)
        vis_a = mask_a
        avail = open_mask ^ mask_a ^ mask_b

    while True:
        if use_bits:
            expansions = 0
            while True:
                # Expand A one level, then B.  Every expansion raises
                # dist_a + dist_b by one, so meeting the other frontier
                # gives the exact shortest length.
                exp = (mask_a << 1) | (mask_a >> 1) | (mask_a << w) | (mask_a >> w)
                if exp & mask_b:
                    return dist_a + dist_b + 1
                mask_a = exp & avail
                if not mask_a:
                    return -1
                avail ^= mask_a
                if switches < 4:
                    vis_a |= mask_a
                dist_a += 1
                exp = (mask_b << 1) | (mask_b >> 1) | (mask_b << w) | (mask_b >> w)
                if exp & mask_a:
                    return dist_a + dist_b + 1
                mask_b = exp & avail
                if not mask_b:
                    return -1
                avail ^= mask_b
                dist_b += 1
                expansions += 2
                if expansions & 15 == 0 and switches < 4:
                    pop = mask_a.bit_count()
                    other = mask_b.bit_count()
                    if other > pop:
                        pop = other
                    # Thin, slow-growing frontier: corridors.  Cell BFS
                    # pays per frontier cell instead of per grid word.
                    if pop < thresh and pop * 4 < expansions + dist_a + dist_b:
                        break
            # Hand over to cell BFS.  Only vis_a was maintained;
            # vis_b = open ^ avail ^ vis_a by construction.
            switches += 1
            for i in _bits_to_cells(vis_a, total):
                grid[i] = 1
            for i in _bits_to_cells(open_mask ^ avail ^ vis_a, total):
                grid[i] = 2
            front_a = _bits_to_cells(mask_a, total)
            front_b = _bits_to_cells(mask_b, total)
            use_bits = False
        else:
            expansions = 0
            while front_a and front_b:
                if len(front_a) <= len(front_b):
                    front, own, other = front_a, 1, 2
                    from_a = True
                else:
                    front, own, other = front_b, 2, 1
                    from_a = False
                nxt = []
                append = nxt.append
                for u in front:
                    v = u - 1
                    b = grid[v]
                    if b == 46:
                        grid[v] = own
                        append(v)
                    elif b == other:
                        return dist_a + dist_b + 1
                    v = u + 1
                    b = grid[v]
                    if b == 46:
                        grid[v] = own
                        append(v)
                    elif b == other:
                        return dist_a + dist_b + 1
                    v = u - w
                    b = grid[v]
                    if b == 46:
                        grid[v] = own
                        append(v)
                    elif b == other:
                        return dist_a + dist_b + 1
                    v = u + w
                    b = grid[v]
                    if b == 46:
                        grid[v] = own
                        append(v)
                    elif b == other:
                        return dist_a + dist_b + 1
                if from_a:
                    front_a = nxt
                    dist_a += 1
                else:
                    front_b = nxt
                    dist_b += 1
                expansions += 1
                if (expansions & 15 == 0 and switches < 4 and total > 12000
                        and len(front_a) > thresh * 2
                        and len(front_b) > thresh * 2):
                    break
            else:
                return -1
            if not front_a or not front_b:
                return -1
            # Hand over to bitset BFS.
            switches += 1
            raw = bytes(grid)
            vis_a = int(raw.translate(_MARK_A), 2)
            open_mask = int(raw.translate(_OPEN), 2)
            avail = open_mask ^ vis_a ^ int(raw.translate(_MARK_B), 2)
            mask_a = _cells_to_bits(front_a, total)
            mask_b = _cells_to_bits(front_b, total)
            use_bits = True


def run(data):
    answers = []
    for chunk in data.split(b"\n\n"):
        if chunk.endswith(b"\n"):
            chunk = chunk[:-1]
        if not chunk:
            continue
        answers.append(str(solve_maze(chunk.split(b"\n"))))
    if not answers:
        return b""
    return ("\n".join(answers) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = run(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
