"""Runs the scenarios and draws the figures used in the write-up."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from runes import level_cost, simulate, baumol_threshold, SKILLS

plt.rcParams.update({"figure.dpi": 150, "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False})
COLS = ["#2b6f3e", "#b8860b", "#9b2c2c"]
KS = [1, 1.5, 2, 3, 4, 6, 8, 12]

# 1. Real data: rune cost per level
lv = np.arange(1, 151)
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.plot(lv, [level_cost(l) for l in lv], color="#b8860b")
for l in (50, 100, 150):
    ax.annotate(f"level {l}: {level_cost(l):,} runes", (l, level_cost(l)), xytext=(-8, 4),
                textcoords="offset points", ha="right", fontsize=8)
ax.set(xlabel="Current level", ylabel="Runes for the next level",
       title="Real data: the level-up price curve (game formula)", ylim=(-7000, 175000))
fig.tight_layout(); fig.savefig("fig1_cost_curve.png"); plt.close(fig)

# 2-3. Thresholds by skill
res = {n: [simulate(k, l) for k in KS] for n, l in SKILLS.items()}
fig, ax = plt.subplots(figsize=(7, 3.6))
for (n, rows), c in zip(res.items(), COLS):
    ax.plot(KS, [r[0] for r in rows], "o-", color=c, label=n, ms=3)
    t = baumol_threshold(SKILLS[n])
    ax.axvline(t, color=c, ls=":", lw=1)
ax.set(xlabel="Runes carried before going back to a grace (in levels' worth)",
       ylabel="Levels gained per hour", title="Spend early. Only confident players should carry a bank",
       ylim=(-0.2, 6.6))  # headroom so the legend clears the curves
ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig("fig2_levels_per_hour.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 3.4))
for (n, rows), c in zip(res.items(), COLS):
    ax.plot(KS, [100 * r[1] for r in rows], "o-", color=c, label=n, ms=3)
ax.set(xlabel="Runes carried before going back to a grace (in levels' worth)",
       ylabel="% of earned runes lost for good", title="Hoarding is what makes deaths expensive")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig("fig3_runes_lost.png"); plt.close(fig)

# 4. Design lever: recovery chance vs the gap between players
qs = [0.3, 0.5, 0.7, 0.9, 1.0]
gap = []
conf, strug = SKILLS["Confident player (dies every 40 min)"], SKILLS["Struggling player (every 6 min)"]
for q in qs:
    best = lambda lam: max(simulate(k, lam, recovery_p=q, n_paths=250)[0] for k in KS[:5])
    gap.append(best(conf) / best(strug))
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.plot([100 * q for q in qs], gap, "o-", color="#2b6f3e")
ax.set(xlabel="Chance of recovering your runes after a death (%)",
       ylabel="Progress speed, confident vs\nstruggling player (x times)",
       title="Design lever: the recovery rule widens or narrows the skill gap")
fig.tight_layout(); fig.savefig("fig4_recovery_lever.png"); plt.close(fig)

for n, rows in res.items():
    print(n, "T*=%.2f" % baumol_threshold(SKILLS[n]),
          [(k, round(r[0], 2), round(r[1], 3)) for k, r in zip(KS, rows)])
print("gap by q", list(zip(qs, np.round(gap, 2))))
