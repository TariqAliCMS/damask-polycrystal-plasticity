"""Stress-strain tables and figures from DAMASK postResults output.

    python scripts/analysis.py <runs_dir> <repo_dir>

<runs_dir>/poly20_<grid>/<case>/postProc/avg_*.txt         volume-averaged F and P per increment
<runs_dir>/poly20_<grid>/<case>/postProc/*_inc30.txt       full field at the last increment
<runs_dir>/poly20_<grid>/<case>/postProc_slip/*_inc30.txt  accumulated shear on the 12 slip systems
"""
import glob
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 19, "axes.titlesize": 19, "legend.fontsize": 16,
                     "lines.linewidth": 3.2, "lines.markersize": 8, "axes.linewidth": 1.5})

CASES = [("c5pct", "compress", "compression"), ("t5pct", "tension", "tension"),
         ("s5pct", "shear", "shear")]
GRIDS = ["64x64x32", "128x128x64"]


def read_table(path):
    lines = open(path).read().splitlines()
    nhead = int(lines[0].split()[0])
    cols = lines[nhead].split()
    data = np.array([[float(v) for v in l.split()] for l in lines[nhead + 1:] if l.strip()])
    return cols, data


def tensors(cols, data, name):
    i = cols.index(f"1_{name}")
    return data[:, i:i + 9].reshape(-1, 3, 3).transpose(0, 2, 1)


def cauchy_vm(F, P):
    J = np.linalg.det(F)
    s = np.einsum("nij,nkj->nik", P, F) / J[:, None, None]
    d = s - np.trace(s, axis1=1, axis2=2)[:, None, None] / 3 * np.eye(3)
    return s, np.sqrt(1.5 * np.einsum("nij,nij->n", d, d))


def stress_strain(runs, grid, case, name):
    path = glob.glob(f"{runs}/poly20_{grid}/{case}/postProc/avg_*_{name}.txt")[0]
    cols, data = read_table(path)
    F, P = tensors(cols, data, "f"), tensors(cols, data, "p")
    s, vm = cauchy_vm(F, P)
    strain = 2 * F[:, 0, 2] if case == "s5pct" else F[:, 2, 2] - 1
    return data[:, 0].astype(int), F, s, vm, strain


def write_tables(runs, out):
    os.makedirs(out, exist_ok=True)
    curves = {}
    for grid in GRIDS:
        for case, name, label in CASES:
            inc, F, s, vm, strain = stress_strain(runs, grid, case, name)
            curves[(grid, label)] = (strain, vm)
            path = f"{out}/stress_strain_{label}_{grid}.csv"
            with open(path, "w") as f:
                f.write("increment,F11,F22,F33,F13,sigma11_Pa,sigma22_Pa,sigma33_Pa,sigma13_Pa,von_mises_Pa\n")
                for k in range(len(inc)):
                    f.write(f"{inc[k]},{F[k,0,0]:.8f},{F[k,1,1]:.8f},{F[k,2,2]:.8f},{F[k,0,2]:.8f},"
                            f"{s[k,0,0]:.6e},{s[k,1,1]:.6e},{s[k,2,2]:.6e},{s[k,0,2]:.6e},{vm[k]:.6e}\n")
    return curves


def fig_curves(curves, out):
    fig, ax = plt.subplots(1, 3, figsize=(15, 5.2), sharey=True)
    xl = {"compression": "axial strain (%)", "tension": "axial strain (%)",
          "shear": "engineering shear strain (%)"}
    for a, (_, _, label) in zip(ax, CASES):
        x, y = curves[("64x64x32", label)]
        a.plot(100 * np.abs(x), y / 1e6, "-", color="#c0392b", label="64 × 64 × 32")
        x, y = curves[("128x128x64", label)]
        a.plot(100 * np.abs(x[::3]), y[::3] / 1e6, "o", color="#1f3b57", mfc="white",
               mew=2, label="128 × 128 × 64")
        a.set_title(label); a.set_xlabel(xl[label]); a.grid(alpha=0.3)
    ax[0].set_ylabel("von Mises stress (MPa)")
    ax[2].legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(f"{out}/fig1_stress_strain.png", dpi=200)
    plt.close(fig)


def fig_maps(runs, out, grid="64x64x32"):
    fig, ax = plt.subplots(2, 3, figsize=(14, 8.0))
    for c, (case, name, label) in enumerate(CASES):
        cols, d = read_table(glob.glob(f"{runs}/poly20_{grid}/{case}/postProc/*_{name}_inc30.txt")[0])
        n = [int(v) for v in grid.split("x")]
        F, P = tensors(cols, d, "f"), tensors(cols, d, "p")
        _, vm = cauchy_vm(F, P)
        g = d[:, cols.index("grain")] if "grain" in cols else None
        vm = vm.reshape(n[2], n[1], n[0])[n[2] // 2] / 1e6
        cs, ds = read_table(glob.glob(f"{runs}/poly20_{grid}/{case}/postProc_slip/*_{name}_inc30.txt")[0])
        i0 = cs.index("1_accumulatedshear_slip")
        slip = np.abs(ds[:, i0:i0 + 12]).sum(1).reshape(n[2], n[1], n[0])[n[2] // 2]
        im0 = ax[0, c].imshow(vm, origin="lower", cmap="magma")
        im1 = ax[1, c].imshow(slip, origin="lower", cmap="viridis")
        ax[0, c].set_title(label)
        for a, im, lab in ((ax[0, c], im0, "MPa"), (ax[1, c], im1, "")):
            a.set_xticks([]); a.set_yticks([])
            cb = fig.colorbar(im, ax=a, fraction=0.046, pad=0.03)
            if lab: cb.set_label(lab)
    ax[0, 0].set_ylabel("von Mises stress")
    ax[1, 0].set_ylabel("accumulated slip")
    fig.tight_layout()
    fig.savefig(f"{out}/fig2_stress_and_slip_maps.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    runs, repo = sys.argv[1], sys.argv[2]
    curves = write_tables(runs, f"{repo}/results")
    for (grid, label), (x, y) in sorted(curves.items()):
        print(f"{grid:11s} {label:12s} final strain {100*abs(x[-1]):5.2f} %  von Mises {y[-1]/1e6:7.2f} MPa")
    fig_curves(curves, f"{repo}/docs/figures")
    fig_maps(runs, f"{repo}/docs/figures")
    print("figures written")
