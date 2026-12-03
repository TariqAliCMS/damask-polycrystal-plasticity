import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 20, "font.weight": "bold", "axes.labelweight": "bold",
                     "axes.linewidth": 2.2, "xtick.major.width": 2, "ytick.major.width": 2,
                     "xtick.major.size": 7, "ytick.major.size": 7, "xtick.direction": "in",
                     "ytick.direction": "in", "legend.fontsize": 18, "lines.linewidth": 3.6})

def eq_strain(d):
    e = np.zeros((len(d), 3, 3))
    e[:, 0, 0] = d["F11"] - 1; e[:, 1, 1] = d["F22"] - 1; e[:, 2, 2] = d["F33"] - 1
    e[:, 0, 2] = e[:, 2, 0] = d["F13"]
    dev = e - np.trace(e, axis1=1, axis2=2)[:, None, None] / 3 * np.eye(3)
    return np.sqrt(2 / 3 * np.einsum("nij,nij->n", dev, dev))

res, out, grid = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "128x128x64"
fig, ax = plt.subplots(figsize=(10, 7.4))
for case, col, ls in (("compression", "#c0392b", "-"), ("tension", "#1f3b57", "--"), ("shear", "#239b56", "-.")):
    d = np.genfromtxt(f"{res}/stress_strain_{case}_{grid}.csv", delimiter=",", names=True)
    ax.plot(100 * eq_strain(d), d["von_mises_Pa"] / 1e6, ls, color=col, label=case)
ax.set_xlabel(r"equivalent total strain  $\varepsilon_{eq}$ (%)")
ax.set_ylabel(r"von Mises stress  $\sigma_{vM}$ (MPa)")
ax.set_xlim(left=0)
ax.legend(frameon=False, loc="lower right")
ax.tick_params(top=True, right=True)
fig.tight_layout()
fig.savefig(out, dpi=200)
print("wrote", out)
