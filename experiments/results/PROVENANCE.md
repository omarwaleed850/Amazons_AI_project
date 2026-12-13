# Provenance of the CSV files

`bench.csv` holds the runs of one session on one machine. Two further sets were
measured later, on different machines, and live in their own files so the seconds
in `bench.csv` stay comparable with each other. Node counts do not depend on the
machine: the search is deterministic, so a rerun of a configuration reproduces its
node count exactly.

## bench_h2_d2_later.csv

The five depth-2 plain-minimax runs with H2 that the original session did not
attempt. Table 2b shows their node counts and leaves their time out.

## bench_h1_d2_later.csv

The depth-2 plain-minimax runs with H1 that the original session did not attempt.
Table 2 shows their node counts and leaves their time out. The opening position is the
long one: 4,311,504 nodes, 18 minutes 40 seconds on the machine that ran it, which is
why it was not part of the original session.

Measured with:

```
python3 experiments/run_experiments.py --suite bench --config minimax-H1-d2 --positions <position>
```

on modal, Intel(R) Xeon(R) Platinum 8375C CPU @ 2.90GHz, Python 3.10.12.

| position | nodes | time (s) | completed depth |
| --- | --- | --- | --- |
| start | 4311504 | 1119.6836 | 2 |
| p10 | 697237 | 139.3648 | 2 |
| p20 | 328237 | 37.3219 | 2 |
| p30 | 32132 | 2.2567 | 2 |
| p40 | 9420 | 0.3967 | 2 |
