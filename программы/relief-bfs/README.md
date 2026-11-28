# relief-bfs — exact search for the number of actions (stretches + ungluing)

- `bfs.cpp W H D` — all shapes reachable in ≤ D actions in a W×H box (P3, P5 with glue transfer, β− "unglue all"); prints the least number of actions for every relief with a full base row. `cmp.py` compares with the column model 1+R(H) (74 of 216 reliefs in 3×6 are cheaper than the column model).
- `dump.cpp` + `comb.py` — checks that shapes with ℓ_α ≤ 2 are exactly combs (4×5 box: 460 shapes).
- `bfs3.cpp`, `bfs4.cpp` (`-DNOBETA=0/1`) — check of the conjecture c_k(O) ≤ 2^(ℓ−1) (distinct line counts).
