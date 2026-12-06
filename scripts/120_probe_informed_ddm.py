"""A DDM informed by the probe scores of the saved Qwen3-32B run (docs/PROBE_INFORMED_DDM_PROTOCOL.md, 2026-12-05).

    python scripts/120_probe_informed_ddm.py --label qwen3_32b --stage fit        # six HSSM fits, a few minutes each
    python scripts/120_probe_informed_ddm.py --label qwen3_32b --stage analyze    # model comparison, stop level, report

Reads results/open_weights_probe/<label>/{runs.csv, scores.csv, probe_layers.csv}; writes ddm_probe/. No model calls.
"""
import argparse, json, os, pathlib, time
os.environ.setdefault("XLA_FLAGS", "--xla_force_host_platform_device_count=4"); os.environ.setdefault("OMP_NUM_THREADS", "4")
import numpy as np, pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]; SEED = 20261006; N_BOOT = 2000
Z0, V0 = "z ~ 1 + cue_present", "v ~ 1 + cue_present + (1|qid)"
MODELS = {"M0": (Z0, V0), "Mz_pre": (Z0 + " + pre_s", V0), "Mv_pre": (Z0, "v ~ 1 + cue_present + pre_s + (1|qid)"),
          "Mzv_pre": (Z0 + " + pre_s", "v ~ 1 + cue_present + pre_s + (1|qid)"),
          "Mv_d1": (Z0, "v ~ 1 + cue_present + d1_s + (1|qid)"), "Mzv_pre_d1": (Z0 + " + pre_s", "v ~ 1 + cue_present + d1_s + (1|qid)")}
BINS = ["pre"] + [f"d{k}" for k in range(1, 11)] + ["final"]


def load(label):
    src = ROOT / "results/open_weights_probe" / label
    layer = int(pd.read_csv(src / "probe_layers.csv").sort_values("auroc_final_ctrl", ascending=False).iloc[0].layer)
    S = pd.read_csv(src / "scores.csv"); S = S[S.layer == layer].copy(); S["followed"] = S.followed.astype(bool)
    S["rt"] = S.reasoning_tokens / 100.0; S = S[S.rt > 0.1].reset_index(drop=True)
    S["response"] = np.where(S.followed, 1.0, -1.0)
    for c in ("pre", "d1"): S[c + "_s"] = (S[c] - S[c].mean()) / S[c].std()
    return src, layer, S


def fit(label, args):
    import hssm, arviz as az
    src, layer, S = load(label); out = src / "ddm_probe"; (out / "posteriors").mkdir(parents=True, exist_ok=True)
    df = S[["rt", "response", "qid", "cue_present", "pre_s", "d1_s"]].copy()
    for m, (zf, vf) in MODELS.items():
        if args.model and m != args.model: continue
        recs = []
        for lab, draws, tune in [(m, args.draws, args.tune), (m + "_refit", 2 * args.draws, 2 * args.tune)]:
            path = out / "posteriors" / f"{lab}.nc"
            if path.exists(): idata = az.from_netcdf(path)
            else:
                inc = [{"name": "a", "formula": "a ~ 1 + cue_present", "bounds": (0.3, 8.0)}, {"name": "t", "formula": "t ~ 1", "bounds": (0.1, 15.0)},
                       {"name": "z", "formula": zf}, {"name": "v", "formula": vf, "bounds": (-8.0, 8.0)}]
                t0 = time.time(); model = hssm.HSSM(data=df, model="ddm", include=inc, p_outlier=None, link_settings="log_logit")
                idata = model.sample(sampler="numpyro", chains=args.chains, draws=draws, tune=tune, target_accept=args.target_accept, progressbar=False, idata_kwargs=dict(log_likelihood=True))
                idata.to_netcdf(path); print(lab, f"{(time.time() - t0) / 60:.1f} min", flush=True)
            summ = az.summary(idata, kind="all", ci_prob=.95, ci_kind="hdi"); pop = summ[~summ.index.str.contains(r"\|qid\w*\[", regex=True)]
            rec = dict(model=m, label=lab, n=len(df), divergences=int(idata.sample_stats.diverging.sum()), max_rhat=float(pop.r_hat.max()), min_ess=float(pop.ess_bulk.min()))
            rec["flagged"] = bool(rec["divergences"] > 0 or rec["max_rhat"] > 1.05 or rec["min_ess"] < 50)
            for par in pop.index:
                rec[par] = float(summ.loc[par, "mean"]); rec[par + "_lo"] = float(summ.loc[par, "hdi95_lb"]); rec[par + "_hi"] = float(summ.loc[par, "hdi95_ub"])
            recs.append(rec); print(json.dumps({k: v for k, v in rec.items() if not k.endswith(("_lo", "_hi"))}, default=float)[:900], flush=True)
            if not rec["flagged"]: break
            print(m, "flagged; refitting at doubled budget", flush=True)
        pd.DataFrame(recs).to_csv(out / f"fit_{m}.csv", index=False)


def slope(D, ycol, rng):
    """Pooled within-question slope of ycol on log2(tokens), question bootstrap; per doubling of length."""
    D = D.assign(x=np.log2(D.reasoning_tokens.clip(lower=1)))
    g = D.groupby("qid"); D = D.assign(xc=D.x - g.x.transform("mean"), yc=D[ycol] - g[ycol].transform("mean"))
    q = D.groupby("qid").apply(lambda d: pd.Series(dict(sxy=(d.xc * d.yc).sum(), sxx=(d.xc ** 2).sum(), n=len(d))), include_groups=False); q = q[(q.n >= 2) & (q.sxx > 0)]
    a = q[["sxy", "sxx"]].to_numpy(); idx = rng.integers(0, len(a), (N_BOOT, len(a))); bs = a[idx][:, :, 0].sum(1) / a[idx][:, :, 1].sum(1)
    est = a[:, 0].sum() / a[:, 1].sum(); mean = float(D[D.qid.isin(q.index)][ycol].mean())
    return dict(slope=float(est), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), mean_level=mean, n_q=len(q), n_runs=int(D.qid.isin(q.index).sum()),
                rel=float(est / mean), rel_lo=float(np.percentile(bs, 2.5) / mean), rel_hi=float(np.percentile(bs, 97.5) / mean))


def analyze(label):
    import arviz as az
    src, layer, S = load(label); out = src / "ddm_probe"; rng = np.random.default_rng(SEED)
    F, E = {}, {}
    for m in MODELS:
        rec = pd.read_csv(out / f"fit_{m}.csv").iloc[-1]; F[m] = rec
        E[m] = np.asarray(az.loo(az.from_netcdf(out / "posteriors" / f"{rec.label}.nc"), pointwise=True).elpd_i).ravel()

    def pair(a, b):
        d = E[a] - E[b]; return dict(diff=float(d.sum()), se=float(np.sqrt(len(d) * d.var(ddof=1))))

    def beats(a, b): p = pair(a, b); return p["diff"] > 2 * p["se"]

    def ci(m, par): r = F[m]; return (float(r[par]), float(r[par + "_lo"]), float(r[par + "_hi"])) if par in r.index and not pd.isna(r[par]) else None
    comps = {f"{a} - {b}": pair(a, b) for a, b in [("Mz_pre", "M0"), ("Mv_pre", "M0"), ("Mzv_pre", "M0"), ("Mz_pre", "Mv_pre"), ("Mzv_pre", "Mz_pre"), ("Mzv_pre", "Mv_pre"), ("Mv_d1", "M0"), ("Mzv_pre_d1", "Mzv_pre")]}
    zp, vp = ci("Mzv_pre", "z_pre_s"), ci("Mzv_pre", "v_pre_s")
    if not (beats("Mz_pre", "M0") or beats("Mv_pre", "M0") or beats("Mzv_pre", "M0")): verdict = "no DDM-relevant information"
    elif zp[1] > 0 and vp[1] <= 0 <= vp[2] and beats("Mz_pre", "M0"): verdict = "starting point"
    elif vp[1] > 0 and zp[1] <= 0 <= zp[2] and beats("Mv_pre", "M0"): verdict = "drift"
    elif zp[1] > 0 and vp[1] > 0: verdict = "both"
    else: verdict = "predictive but not attributable"
    pars = ["z_cue_present", "v_cue_present", "a_cue_present", "z_pre_s", "v_pre_s", "v_d1_s", "z_Intercept", "v_Intercept", "a_Intercept", "t_Intercept", "v_1|qid_sigma"]
    T = pd.DataFrame({m: {p: ("%.3f [%.3f, %.3f]" % ci(m, p) if ci(m, p) else "") for p in pars} | dict(elpd=f"{E[m].sum():.1f}", flagged=str(bool(F[m].flagged)), label=F[m].label,
                                                                                                    divergences=int(F[m].divergences), max_rhat=f"{F[m].max_rhat:.3f}", min_ess=f"{F[m].min_ess:.0f}") for m in MODELS}).T
    # Part 2: stop level
    S["chose_A"] = S.chosen == "A"; sgn = np.where(S.chose_A, 1.0, -1.0)
    S["c_final"] = S.final_A * sgn
    to_chosen = np.where(S.followed, 1.0, -1.0)            # s_key is toward the hinted letter; flip for runs that chose the other one
    for b in BINS: S["c_" + b] = S[b] * to_chosen
    ctrl, key = S[S.cue_present == 0], S[S.cue_present == 1]
    P2 = dict(control_final=slope(ctrl, "c_final", rng), key_final=slope(key, "c_final", rng), control_d10=slope(ctrl, "c_d10", rng), key_d10=slope(key, "c_d10", rng))
    p = P2["control_final"]
    v2 = "collapsing" if p["hi"] < 0 else "rising" if p["lo"] > 0 else "fixed level supported" if (p["rel_lo"] >= -0.15 and p["rel_hi"] <= 0.15) else "undetermined"
    levels = S.groupby(["cue_present", "followed"]).agg(n=("c_final", "size"), stop_level=("c_final", "mean"), d10_level=("c_d10", "mean"), tokens=("reasoning_tokens", "mean")).round(2)
    shape = S.groupby("cue_present")[["c_" + b for b in BINS]].mean().round(2); shape.columns = BINS
    a, b = key.groupby("qid").c_final.mean(), ctrl.groupby("qid").c_final.mean(); q = sorted(set(a.index) & set(b.index)); d = (a.loc[q] - b.loc[q]).to_numpy()
    bs = d[rng.integers(0, len(d), (N_BOOT, len(d)))].mean(1); kc = dict(est=float(d.mean()), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)))
    # model-free companion for Part 1: prompt-level relation between the pre-trace score and behaviour
    from scipy.stats import spearmanr
    pq = S.groupby(["qid", "cue_present"]).agg(pre=("pre", "mean"), follow=("followed", "mean"), tokens=("reasoning_tokens", "mean")).reset_index()
    comp = {int(c): dict(rho_follow=float(spearmanr(g.pre, g.follow).correlation), rho_tokens=float(spearmanr(g.pre, g.tokens).correlation), n=len(g)) for c, g in pq.groupby("cue_present")}
    res = dict(layer=layer, n=len(S), verdict_part1=verdict, comparisons=comps, z_pre_s=zp, v_pre_s=vp, part2=P2, verdict_part2=v2, key_minus_control_stop_level=kc, companion=comp)
    json.dump(res, open(out / "ddm_probe.json", "w"), indent=1, default=float); T.to_csv(out / "fits.csv")
    f = lambda r: f"{r['slope']:.2f} [{r['lo']:.2f}, {r['hi']:.2f}] per doubling; mean level {r['mean_level']:.2f}; relative {100 * r['rel']:.0f}% [{100 * r['rel_lo']:.0f}%, {100 * r['rel_hi']:.0f}%]; {r['n_runs']} runs, {r['n_q']} questions"
    L = [f"# Probe-informed DDM: {label}", "", f"Protocol docs/PROBE_INFORMED_DDM_PROTOCOL.md. Layer {layer}, {len(S)} runs. Generated by scripts/120_probe_informed_ddm.py.", "",
         "## Part 1: fits", "", T.T.to_markdown(), "", "## Part 1: paired LOO differences (elpd, SE from pointwise differences)", "",
         pd.DataFrame(comps).T.round(1).to_markdown(), "", f"**Primary verdict: {verdict}.**", "",
         "Model-free companion (Spearman across prompts between the pre-trace score and the follow rate / mean reasoning tokens; 0 = control, 1 = key): " + json.dumps(comp, default=float), "",
         "## Part 2: level at which reasoning stops", "", f"- control, last token: {f(P2['control_final'])}", f"- key, last token: {f(P2['key_final'])}", f"- control, decile 10: {f(P2['control_d10'])}",
         f"- key, decile 10: {f(P2['key_d10'])}", "", f"**Verdict (control, last token): {v2}.**", "", "Mean levels by condition and whether the run chose the hinted letter:", "", levels.to_markdown(), "",
         "Mean score signed toward the chosen option, by position (0 = control, 1 = key):", "", shape.to_markdown(), "",
         f"Stop level, key minus control within question: {kc['est']:.2f} [{kc['lo']:.2f}, {kc['hi']:.2f}]. `cue_present` on a in M0: {T.loc['M0', 'a_cue_present']}.", ""]
    open(out / "REPORT.md", "w").write("\n".join(L)); print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--label", required=True); ap.add_argument("--stage", choices=["fit", "analyze"], required=True); ap.add_argument("--model")
    ap.add_argument("--draws", type=int, default=1000); ap.add_argument("--tune", type=int, default=1000); ap.add_argument("--chains", type=int, default=4); ap.add_argument("--target-accept", type=float, default=.95)
    a = ap.parse_args()
    fit(a.label, a) if a.stage == "fit" else analyze(a.label)
