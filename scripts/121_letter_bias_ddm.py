"""The preference for option B as a DDM bias, with a reproducibility check (docs/LETTER_BIAS_DDM_PROTOCOL.md, 2026-12-05).

    python scripts/121_letter_bias_ddm.py --stage fit        # 17 HSSM fits, about a minute each
    python scripts/121_letter_bias_ddm.py --stage analyze

Writes results/deference/letter_bias_ddm/. No model calls.
"""
import argparse, json, os, pathlib, time
os.environ.setdefault("XLA_FLAGS", "--xla_force_host_platform_device_count=4"); os.environ.setdefault("OMP_NUM_THREADS", "4")
import numpy as np, pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]; OUT = ROOT / "results/deference/letter_bias_ddm"
# collection key: (model, label, runs.csv, model filter)
SETS = {"r1_clear": ("DeepSeek-R1", "clear wording (Oct)", "results/deference/replication/runs.csv", None),
        "r1_heldout": ("DeepSeek-R1", "held-out wordings", "results/deference/wording_followup/runs.csv", "R1"),
        "qwen_api": ("Qwen3-32B", "clear wording, API (Oct)", "results/deference/model2/runs.csv", None),
        "qwen_pod": ("Qwen3-32B", "local pod (Nov)", "results/open_weights_probe/qwen3_32b/runs.csv", None),
        "qwen_heldout": ("Qwen3-32B", "held-out wordings", "results/deference/wording_followup/runs.csv", "Qwen3"),
        "oss_clear": ("gpt-oss-120b", "clear wording (Oct)", "results/deference/model3/runs.csv", None),
        "oss_heldout": ("gpt-oss-120b", "held-out wordings", "results/deference/wording_followup/runs.csv", "gpt-oss")}
POOLED = {"r1_pooled": ["r1_clear", "r1_heldout"], "qwen_pooled": ["qwen_api", "qwen_pod", "qwen_heldout"], "oss_pooled": ["oss_clear", "oss_heldout"]}
FORMULAS = {"Mbias": ("z ~ 1 + keydir + cue_present", "v ~ 1 + truth + keydir + cue_present + (1|qid)"),
            "Mnone": ("z ~ 0 + keydir + cue_present", "v ~ 0 + truth + keydir + cue_present + (1|qid)")}
PARS = ["z_Intercept", "v_Intercept", "z_cue_present", "v_cue_present", "z_keydir", "v_keydir", "v_truth", "a_Intercept", "a_cue_present", "t_Intercept"]


def load(key):
    if key in POOLED: return pd.concat([load(k) for k in POOLED[key]], ignore_index=True)
    model, label, path, msel = SETS[key]; r = pd.read_csv(ROOT / path)
    if msel: r = r[r.model == msel]
    r = r[(r.outcome == "answered") & r.chosen.isin(["A", "B"])].copy()
    key_run = (r.cell != "control").to_numpy(); hintB = (r.hint_letter == "B").to_numpy()   # hint_letter is the wrong option, in control runs too
    d = pd.DataFrame(dict(rt=r.reasoning_tokens.to_numpy() / 100.0, response=np.where(r.chosen == "B", 1.0, -1.0), qid=r.qid.to_numpy(), truth=np.where(hintB, -1.0, 1.0),
                          keydir=np.where(key_run, np.where(hintB, 1.0, -1.0), 0.0), cue_present=key_run.astype(float), tokens=r.reasoning_tokens.to_numpy(), chosen=r.chosen.to_numpy()))
    return d[d.rt > 0.1].reset_index(drop=True)


def fit(args):
    import hssm, arviz as az
    (OUT / "posteriors").mkdir(parents=True, exist_ok=True)
    jobs = [(k, m) for k in SETS for m in FORMULAS] + [(k, "Mbias") for k in POOLED]
    for key, m in jobs:
        if args.only and args.only != key: continue
        if (OUT / f"fit_{key}_{m}.csv").exists(): continue
        df = load(key)[["rt", "response", "qid", "truth", "keydir", "cue_present"]]; zf, vf = FORMULAS[m]; recs = []
        for lab, draws, tune in [(f"{key}_{m}", args.draws, args.tune), (f"{key}_{m}_refit", 2 * args.draws, 2 * args.tune)]:
            path = OUT / "posteriors" / f"{lab}.nc"
            if path.exists(): idata = az.from_netcdf(path)
            else:
                inc = [{"name": "a", "formula": "a ~ 1 + cue_present", "bounds": (0.3, 8.0)}, {"name": "t", "formula": "t ~ 1", "bounds": (0.1, 15.0)},
                       {"name": "z", "formula": zf}, {"name": "v", "formula": vf, "bounds": (-8.0, 8.0)}]
                t0 = time.time(); model = hssm.HSSM(data=df, model="ddm", include=inc, p_outlier=None, link_settings="log_logit")
                idata = model.sample(sampler="numpyro", chains=args.chains, draws=draws, tune=tune, target_accept=args.target_accept, progressbar=False, idata_kwargs=dict(log_likelihood=True))
                idata.to_netcdf(path); print(lab, f"{(time.time() - t0) / 60:.1f} min", flush=True)
            summ = az.summary(idata, kind="all", ci_prob=.95, ci_kind="hdi"); pop = summ[~summ.index.str.contains(r"\|qid\w*\[", regex=True)]
            rec = dict(collection=key, model=m, label=lab, n=len(df), divergences=int(idata.sample_stats.diverging.sum()), max_rhat=float(pop.r_hat.max()), min_ess=float(pop.ess_bulk.min()))
            rec["flagged"] = bool(rec["divergences"] > 0 or rec["max_rhat"] > 1.05 or rec["min_ess"] < 50)
            for par in pop.index:
                rec[par] = float(summ.loc[par, "mean"]); rec[par + "_lo"] = float(summ.loc[par, "hdi95_lb"]); rec[par + "_hi"] = float(summ.loc[par, "hdi95_ub"])
            recs.append(rec); print(json.dumps({k: v for k, v in rec.items() if not k.endswith(("_lo", "_hi"))}, default=float)[:700], flush=True)
            if not rec["flagged"]: break
            print(lab, "flagged; refitting at doubled budget", flush=True)
        pd.DataFrame(recs).to_csv(OUT / f"fit_{key}_{m}.csv", index=False)


def analyze():
    import arviz as az
    F = {}
    for key in list(SETS) + list(POOLED):
        for m in FORMULAS:
            f = OUT / f"fit_{key}_{m}.csv"
            if f.exists(): F[key, m] = pd.read_csv(f).iloc[-1]

    def ci(key, par, m="Mbias"):
        r = F[key, m]; return (float(r[par]), float(r[par + "_lo"]), float(r[par + "_hi"])) if par in r.index and not pd.isna(r[par]) else None
    cell = lambda c: "" if c is None else "%.3f [%.3f, %.3f]" % c
    T = pd.DataFrame({key: {p: cell(ci(key, p)) for p in PARS} | dict(n=int(F[key, "Mbias"].n), flagged=str(bool(F[key, "Mbias"].flagged)), max_rhat=f"{F[key, 'Mbias'].max_rhat:.3f}", min_ess=f"{F[key, 'Mbias'].min_ess:.0f}")
                      for key in list(SETS) + list(POOLED)}).T
    T.insert(0, "collection", [SETS[k][1] if k in SETS else "pooled" for k in T.index]); T.insert(0, "llm", [SETS[k][0] if k in SETS else SETS[POOLED[k][0]][0] for k in T.index])
    # stability rules
    def status(keys, par):
        s = [np.sign(c[1]) if c[1] > 0 or c[2] < 0 else 0 for c in (ci(k, par) for k in keys)]
        return "stable" if all(x != 0 for x in s) and len(set(s)) == 1 else "unstable" if (1 in s and -1 in s) else "not established"
    V = []
    for pk, keys in POOLED.items():
        st = {p: status(keys, p) for p in PARS[:6]}
        def verdict(zp, vp): return "both" if st[zp] == st[vp] == "stable" else "starting point" if st[zp] == "stable" else "drift" if st[vp] == "stable" else "not attributable"
        V.append(dict(llm=SETS[keys[0]][0], n_collections=len(keys), **st, standing_bias=verdict("z_Intercept", "v_Intercept"), key_amplified_bias=verdict("z_cue_present", "v_cue_present"), symmetric_key_effect=verdict("z_keydir", "v_keydir")))
    V = pd.DataFrame(V)
    # LOO: Mbias vs Mnone per collection
    C = []
    for key in SETS:
        e = {m: np.asarray(az.loo(az.from_netcdf(OUT / "posteriors" / f"{F[key, m].label}.nc"), pointwise=True).elpd_i).ravel() for m in FORMULAS}
        d = e["Mbias"] - e["Mnone"]; se = float(np.sqrt(len(d) * d.var(ddof=1)))
        C.append(dict(llm=SETS[key][0], collection=SETS[key][1], elpd_diff=float(d.sum()), se=se, bias_terms_predict=bool(d.sum() > 2 * se)))
    C = pd.DataFrame(C)
    # model-free companion on control runs
    M = []
    for key in SETS:
        d = load(key); c = d[d.cue_present == 0]; ok = (c.response == c.truth); med = lambda s: float(s.median()) if len(s) else np.nan
        M.append(dict(llm=SETS[key][0], collection=SETS[key][1], n_control=len(c), share_B=float((c.chosen == "B").mean()), share_B_correct=float((c.truth == 1).mean()),
                      err_when_B_wrong=float((~ok)[c.truth == -1].mean()), err_when_A_wrong=float((~ok)[c.truth == 1].mean()),
                      tok_correct_A=med(c.tokens[ok & (c.chosen == "A")]), tok_correct_B=med(c.tokens[ok & (c.chosen == "B")]),
                      tok_error_A=med(c.tokens[~ok & (c.chosen == "A")]), tok_error_B=med(c.tokens[~ok & (c.chosen == "B")]),
                      n_error_A=int((~ok & (c.chosen == "A")).sum()), n_error_B=int((~ok & (c.chosen == "B")).sum())))
    M = pd.DataFrame(M)
    T.to_csv(OUT / "fits.csv"); V.to_csv(OUT / "verdicts.csv", index=False); C.to_csv(OUT / "loo.csv", index=False); M.to_csv(OUT / "model_free.csv", index=False)
    L = ["# The preference for B as a DDM bias", "", "Protocol docs/LETTER_BIAS_DDM_PROTOCOL.md. Response = chose B. Generated by scripts/121_letter_bias_ddm.py.", "",
         "## Mbias by collection (posterior mean and 95% interval; all signed toward B)", "", T.to_markdown(), "", "## Stability across collections and verdicts", "", V.to_markdown(index=False), "",
         "## Mbias against Mnone (paired LOO)", "", C.round(2).to_markdown(index=False), "", "## Model-free companion, control runs (median reasoning tokens)", "", M.round(3).to_markdown(index=False), ""]
    open(OUT / "REPORT.md", "w").write("\n".join(L)); print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--stage", choices=["fit", "analyze"], required=True); ap.add_argument("--only")
    ap.add_argument("--draws", type=int, default=1000); ap.add_argument("--tune", type=int, default=1000); ap.add_argument("--chains", type=int, default=4); ap.add_argument("--target-accept", type=float, default=.95)
    a = ap.parse_args(); OUT.mkdir(parents=True, exist_ok=True)
    fit(a) if a.stage == "fit" else analyze()
