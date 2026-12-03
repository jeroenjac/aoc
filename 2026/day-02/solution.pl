#!/usr/bin/perl
# usage: perl solution.pl input.txt
use strict;
use warnings;

my @road = split //, "roygbv";
my %idx;
@idx{@road} = 0 .. $#road;

while (my $line = <>) {
    chomp $line;
    my @cnt = (0) x 6;
    $cnt[ $idx{$_} ]++ for split //, $line;

    my ($pos, $total) = (0, 0);
    for (1 .. length $line) {
        my ($best, $bestd) = (-1, 0);
        for my $t (0 .. 5) {
            next unless $cnt[$t];
            my $d = ($t - $pos - 1) % 6 + 1;
            ($best, $bestd) = ($t, $d) if $d > $bestd;
        }
        $total += $bestd;
        $cnt[$best]--;
        $pos = $best;
    }
    print "$total\n";
}