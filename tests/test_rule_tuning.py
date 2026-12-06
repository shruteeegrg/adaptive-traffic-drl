"""Per-junction tuning of the density rule: search, confirmation and the report (comparison function faked, no SUMO)."""
from traffic_drl import report, rule_tuning

START = {"min": 15.0, "max": 40.0, "ratio": 1.5, "gap": 1.0}


def fake_run_factory(waiting):
    """A comparison stand-in: mean waiting is looked up from the rule's settings via `waiting(rule)`; the verdict follows
    the same practical rule as the real one (needs a clear drop against the reference)."""
    def parse(spec):
        kv = dict(i.split("=") for i in spec.split(":")[1].split(","))
        return {"min": float(kv["min"]), "max": float(kv["max"]), "ratio": float(kv["ratio"]), "gap": float(kv["gap"])}

    def run(config, scenarios, controllers, episodes, seed_base, out_dir, reference, log):
        rows, ref = [], None
        for c in controllers:
            label, _, spec = c.partition("=")
            rows.append({"controller": label, "mean": waiting(parse(spec), seed_base)})
        ref = next(r["mean"] for r in rows if r["controller"] == reference)
        for r in rows:
            r["verdict"] = "reference" if r["controller"] == reference else ("better" if ref - r["mean"] >= max(0.05 * ref, 2.0) else "tie")
        return rows, None
    return run


def test_candidates_change_one_setting_and_respect_the_minimum():
    c = rule_tuning.candidates(START, "max")
    assert all(x["min"] == 15.0 and x["max"] >= 15.0 for x in c) and START["max"] not in [x["max"] for x in c]
    assert {x["ratio"] for x in rule_tuning.candidates(START, "ratio")} == {1.0, 2.0, 3.0, 4.0, 6.0}
    assert all(x["max"] == 40.0 and x["gap"] == 1.0 for x in rule_tuning.candidates(START, "ratio"))
    assert rule_tuning.candidates({**START, "min": 45.0}, "max") == [{**START, "min": 45.0, "max": 60.0}, {**START, "min": 45.0, "max": 90.0}]


def test_search_walks_to_the_better_settings_and_ignores_tiny_gains():
    # waiting is lowest at ratio 4 and max 60; gap makes only a 1% difference
    w = lambda r, seed: 20 + 3 * abs(r["ratio"] - 4) + 0.1 * abs(r["max"] - 60) + 0.05 * r["gap"]   # noqa: E731
    run = lambda labelled: {k: w(r, 0) for k, r in labelled.items()}                               # noqa: E731
    best, tried, log = rule_tuning.search(START, run)
    assert best["ratio"] == 4.0 and best["max"] == 60.0 and best["gap"] == 1.0
    assert tried == 5 + 3 + 3 and [s["adopted"] for s in log] == [True, True, False]


def test_nothing_is_changed_when_nothing_clearly_helps(tmp_path):
    out = rule_tuning.tune_rule("c.yaml", "s.yaml", START, str(tmp_path), run_comparison=fake_run_factory(lambda r, seed: 10.0))
    assert out["tuned"] is False and out["rule"] == START and out["confirm"] is None


def test_tuned_settings_are_used_only_if_they_win_on_the_confirmation_seeds(tmp_path):
    helps = lambda r, seed: 30 - (8 if r["ratio"] == 4.0 else 0)                       # noqa: E731
    out = rule_tuning.tune_rule("c.yaml", "s.yaml", START, str(tmp_path), run_comparison=fake_run_factory(helps))
    assert out["tuned"] and out["rule"]["ratio"] == 4.0 and out["confirm"]["verdict"] == "better"
    # a setting that only looks good on the search seeds is thrown away
    overfit = lambda r, seed: 30 - (8 if r["ratio"] == 4.0 and seed == rule_tuning.SEARCH_SEED else 0)   # noqa: E731
    out = rule_tuning.tune_rule("c.yaml", "s.yaml", START, str(tmp_path), run_comparison=fake_run_factory(overfit))
    assert out["tuned"] is False and out["rule"] == START and out["confirm"]["verdict"] == "tie"


def test_confirmation_seeds_are_not_the_test_seeds():
    from traffic_drl import dayplan
    assert len({rule_tuning.SEARCH_SEED, rule_tuning.CONFIRM_SEED, dayplan.EVAL_SEED}) == 3
    assert rule_tuning.CONFIRM_SEED + 1000 < dayplan.EVAL_SEED


def test_report_lists_tuned_and_kept_settings():
    from tests.test_dayplan import _advice
    adv = _advice()
    adv["tune_rule"] = True
    adv["periods"][0].update({"rule_settings": {**START, "ratio": 4.0}, "rule_tuned": True,
                              "rule_tuning": {"tried": 11, "steps": [], "confirm": {"default_mean": 10.0, "tuned_mean": 8.0, "verdict": "better"}}})
    html = report.render_day_report(adv)
    assert "Smart timing settings used" in html and "more than 4 times" in html and "20% less waiting" in html
    adv["periods"][0].update({"rule_tuned": False, "rule_settings": START})
    assert "standard settings were kept" in report.render_day_report(adv)
    assert "Smart timing settings used" not in report.render_day_report(_advice())
