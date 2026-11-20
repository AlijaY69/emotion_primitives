from analysis.scal_design.sim_pos import run, SC, DES
for n in (144, 192):
    print(f"\nD1 hard n={n} K=6 per-position + D9 step-1 clause, floor_noise=True")
    for k, (we, wl) in SC.items():
        print(f"  {k:26s} {run(DES['hard'], n, 6, we, wl, perpos=True, did10=True)}")
