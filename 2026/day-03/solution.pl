#!/usr/bin/perl
# usage: perl solution.pl input.txt
use strict;
use warnings;

my @grid = map { chomp; [ split // ] } <>;
my $h = @grid;
my $w = @{ $grid[0] };

sub is_tree {
    my ($x, $y) = @_;
    return $x >= 0 && $x < $w && $y >= 0 && $y < $h && $grid[$y][$x] eq '#';
}

sub gcd { my ($p, $q) = @_; ($p, $q) = ($q, $p % $q) while $q; return $p }

# Returns (axis-aligned count, rotated count, first rotated square found)
sub count_squares {
    my ($straight, $rotated, $first) = (0, 0, undef);
    for my $y (0 .. $h - 1) {
        for my $x (0 .. $w - 1) {
            next unless $grid[$y][$x] eq '#';
            for my $a (1 .. $w - 1) {
                for my $b (0 .. $h - 1) {
                    next unless is_tree($x + $a,      $y + $b)
                             && is_tree($x + $a - $b, $y + $b + $a)
                             && is_tree($x - $b,      $y + $a);
                    if ($b == 0) { $straight++ }
                    else {
                        $rotated++;
                        $first //= [$x, $y, $a, $b];
                    }
                }
            }
        }
    }
    return ($straight, $rotated, $first);
}

sub solve_part1 { my ($s) = count_squares(); return $s }
sub solve_part2 { my ($s, $r) = count_squares(); return $s + $r }

# --- main ---
my ($straight, $rotated, $first) = count_squares();
print "Part 1: $straight\n";
print "Part 2: ", $straight + $rotated, "\n";

# Highlight only the first rotated square: corners red, edge points yellow
my @mark;
if ($first) {
    my ($x, $y, $a, $b) = @$first;
    my @corner = ([$x, $y], [$x + $a, $y + $b], [$x + $a - $b, $y + $b + $a], [$x - $b, $y + $a]);
    for my $i (0 .. 3) {
        my ($x1, $y1) = @{ $corner[$i] };
        my ($x2, $y2) = @{ $corner[($i + 1) % 4] };
        my $g = gcd(abs($x2 - $x1), abs($y2 - $y1));
        for my $s (0 .. $g) {                  # lattice points on this side
            my ($px, $py) = ($x1 + ($x2 - $x1) * $s / $g, $y1 + ($y2 - $y1) * $s / $g);
            $mark[$py][$px] ||= 1;
        }
    }
    $mark[ $_->[1] ][ $_->[0] ] = 2 for @corner;
}

my @style = ('', "\e[1;33m", "\e[1;31m");
for my $r (0 .. $h - 1) {
    print join('', map {
        my $m = $mark[$r][$_] || 0;
        $m ? $style[$m] . $grid[$r][$_] . "\e[0m" : $grid[$r][$_]
    } 0 .. $w - 1), "\n";
}