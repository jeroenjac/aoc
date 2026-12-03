# usage: awk -f solution.awk input.txt
BEGIN { h = 0 }

{
    w = length($0)
    for (x = 0; x < w; x++) grid[h, x] = substr($0, x + 1, 1)   # grid[row, col], 0-based
    h++
}

function is_tree(x, y) {
    return x >= 0 && x < w && y >= 0 && y < h && grid[y, x] == "#"
}

function gcd(p, q,    t) {
    while (q) { t = p % q; p = q; q = t }
    return p
}

END {
    for (y = 0; y < h; y++)
        for (x = 0; x < w; x++) {
            if (grid[y, x] != "#") continue
            for (a = 1; a < w; a++)
                for (b = 0; b < h; b++) {
                    if (!(is_tree(x + a, y + b) && is_tree(x + a - b, y + b + a) \
                          && is_tree(x - b, y + a))) continue
                    if (b == 0) straight++
                    else {
                        rotated++
                        if (!found) { found = 1; fx = x; fy = y; fa = a; fb = b }
                    }
                }
        }

    print "Part 1: " straight + 0
    print "Part 2: " straight + rotated

    # highlight the first rotated square: corners red (2), edge points yellow (1)
    if (found) {
        cx[0] = fx;           cy[0] = fy
        cx[1] = fx + fa;      cy[1] = fy + fb
        cx[2] = fx + fa - fb; cy[2] = fy + fb + fa
        cx[3] = fx - fb;      cy[3] = fy + fa
        for (i = 0; i < 4; i++) {
            j = (i + 1) % 4
            dx = cx[j] - cx[i]; dy = cy[j] - cy[i]
            d = gcd(dx < 0 ? -dx : dx, dy < 0 ? -dy : dy)
            for (s = 0; s <= d; s++)           # lattice points on this side
                mark[int(cy[i] + dy * s / d), int(cx[i] + dx * s / d)] = 1
        }
        for (i = 0; i < 4; i++) mark[cy[i], cx[i]] = 2
    }

    style[1] = "\033[1;33m"; style[2] = "\033[1;31m"
    for (y = 0; y < h; y++) {
        line = ""
        for (x = 0; x < w; x++) {
            m = ((y, x) in mark) ? mark[y, x] : 0
            line = line (m ? style[m] grid[y, x] "\033[0m" : grid[y, x])
        }
        print line
    }
}