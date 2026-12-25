"""Further statistics of the supplement, computed from the saved results of the notebooks.

1. Relation between metric values and SHAP values (Tables S27 and S39)
2. Agreement of the Direction Index profiles and of the importance values between datasets (Table S38 b)

Usage:
    python supplement_statistics.py --data Dataset_xAI_Bug_Usable50 --extra xai_outputs_Extra50 \
                                    --main xai_outputs_Revision --out statistics
"""
import argparse, itertools, os
import numpy as np
import pandas as pd
from scipy import stats

NAME_IN_MAIN = {"arc": "data_arc", "ivy-2.0": "data_ivy-2.0", "prop-6": "data_prop-6", "redaktor": "data_redaktor"}


def load_result(args, name, seed):
    for path in (os.path.join(args.extra, "cache", f"{name}__seed{seed}.npz"),
                 os.path.join(args.main, "cache", f"{NAME_IN_MAIN.get(name, name)}__seed{seed}.npz")):
        if os.path.exists(path):
            return np.load(path)
    raise FileNotFoundError(f"No saved result for {name}, seed {seed}")


def value_shap_relation(args, names, seeds):
    """Spearman correlation between the value of a metric and its SHAP value."""
    rows = []
    for name in names:
        data = pd.read_csv(os.path.join(args.data, name + ".csv"), low_memory=False)
        for seed in seeds:
            z = load_result(args, name, seed)
            seen = np.isfinite(z["base"])                       # classes with SHAP values
            for j, metric in enumerate(str(c) for c in z["metrics"]):
                v = pd.to_numeric(data[metric]).to_numpy()[seen]
                rho = stats.spearmanr(v, z["phi"][seen, j])[0] if len(np.unique(v)) > 1 else np.nan
                rows.append((name, seed, metric, rho))
    t = pd.DataFrame(rows, columns=["Dataset", "Seed", "Metric", "rho"])
    return t.groupby(["Dataset", "Metric"])["rho"].agg(["mean", "std", "min", "max"]).reset_index()


def profile_agreement(table, project, n_perm=10000, seed=42):
    """Mean Spearman correlation of two rows of a table, inside projects and between projects."""
    names = list(table.index)
    values = {}
    for a, b in itertools.combinations(names, 2):
        ok = table.loc[a].notna() & table.loc[b].notna()
        values[a, b] = stats.spearmanr(table.loc[a][ok], table.loc[b][ok])[0]
    pairs, r = list(values), np.array(list(values.values()))
    index = {n: i for i, n in enumerate(names)}
    i, j = np.array([index[a] for a, _ in pairs]), np.array([index[b] for _, b in pairs])
    label = np.array([project[n] for n in names])

    def difference(lab):
        same = lab[i] == lab[j]
        return r[same].mean() - r[~same].mean()

    rng, observed = np.random.default_rng(seed), difference(label)
    larger = sum(difference(rng.permutation(label)) >= observed for _ in range(n_perm))
    same = label[i] == label[j]
    return {"Pairs_same": int(same.sum()), "Mean_same": r[same].mean(), "Median_same": np.median(r[same]),
            "Pairs_different": int((~same).sum()), "Mean_different": r[~same].mean(),
            "Median_different": np.median(r[~same]), "p": (larger + 1) / (n_perm + 1)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for a in ("data", "extra", "main", "out"):
        ap.add_argument("--" + a, required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    info = pd.read_csv(os.path.join(args.extra, "tables", "E01_datasets.csv")).set_index("Dataset")
    da = pd.read_csv(os.path.join(args.extra, "tables", "E04_direction_aware_mean_sd.csv"))
    keep = ["Dataset", "Metric", "Rank", "D", "I_total", "Group"]

    main_sets = list(info.index[info["Group"] == "main"])
    t18 = value_shap_relation(args, main_sets, range(42, 52)).merge(da[keep], on=["Dataset", "Metric"])
    t50 = value_shap_relation(args, list(info.index), [42]).drop(columns="std").merge(da[keep], on=["Dataset", "Metric"])
    t18.to_csv(os.path.join(args.out, "value_shap_relation_main.csv"), index=False)
    t50.to_csv(os.path.join(args.out, "value_shap_relation_all_seed42.csv"), index=False)
    top = t18[t18["Rank"] <= 10]
    print("Main datasets, top ten:", len(top), "entries;", int((top["mean"] >= 0.3).sum()), "increasing,",
          int((top["mean"] <= -0.3).sum()), "decreasing,", int((top["D"] < 0).sum()), "with a negative Direction Index")
    top = t50[t50["Rank"] <= 10].assign(majority=lambda q: q["Dataset"].map(info["Buggy_share"]) > 0.5)
    print(top.groupby("majority").apply(lambda q: pd.Series({
        "entries": len(q), "increasing": int((q["mean"] >= 0.3).sum()), "decreasing": int((q["mean"] <= -0.3).sum())}),
        include_groups=False).to_string())

    da = da[da["I_total"] > 0]                                    # ce is zero for all classes of tomcat
    d = da.pivot(index="Dataset", columns="Metric", values="D")
    project = {n: n if n.startswith("prop-") else info.loc[n, "Project"] for n in d.index}    # prop-1 to prop-6: six systems
    rows = {"Direction Index, dataset mean subtracted": profile_agreement(d.sub(d.mean(axis=1), axis=0), project),
            "Total importance": profile_agreement(da.pivot(index="Dataset", columns="Metric", values="I_total"), project)}
    out = pd.DataFrame(rows).T.rename_axis("Profile").reset_index()
    out.to_csv(os.path.join(args.out, "profile_agreement.csv"), index=False)
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
