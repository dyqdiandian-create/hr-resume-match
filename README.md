# HR Resume Match

Rank candidates against a job description with a transparent, deterministic
score — every point is explained by visible factors. Zero dependencies
(Python 3 standard library), runs fully offline, no API key needed for ranking.

**Who it is for:** small HR teams and recruiting agencies who want a fast,
auditable first-pass shortlist before human review.

## Quick start (30 seconds)

```bash
git clone https://github.com/dyqdiandian-create/hr-resume-match.git
cd hr-resume-match
python3 hr_match.py --rank examples/rank.txt
```

Output (one JSON line per candidate, best first):

```json
{"candidate_index": 0, "score": 88.3, "factors": {"skill": 1.0, "experience": 1.0, "semantic": 0.532}, "required": ["docker", "fastapi", "mysql", "python"], "matched": ["docker", "fastapi", "mysql", "python"], "adjacent": [], "missing": [], "protected_masked": false}
{"candidate_index": 2, "score": 63.06, "factors": {"skill": 0.625, "experience": 1.0, "semantic": 0.348}, "required": ["docker", "fastapi", "mysql", "python"], "matched": ["python"], "adjacent": ["docker", "fastapi", "mysql"], "missing": [], "protected_masked": false}
{"candidate_index": 1, "score": 35.31, "factors": {"skill": 0.25, "experience": 0.667, "semantic": 0.329}, "required": ["docker", "fastapi", "mysql", "python"], "matched": ["mysql"], "adjacent": [], "missing": ["docker", "fastapi", "python"], "protected_masked": false}
```

Input format: first line is the job, every following line is one candidate.
See [examples/rank.txt](examples/rank.txt).

## How scoring works

- **Skill (55 pts)** — required skills matched directly; adjacent skills
  (e.g. Django for FastAPI, PostgreSQL for MySQL) earn half credit via a
  small skill graph.
- **Experience (20 pts)** — candidate years vs. required years, capped at 1.0.
- **Semantic (25 pts)** — offline character n-gram cosine proxy. It is a
  proxy, not a vector model; it can be swapped for BGE-M3 / Qwen3-Embedding
  without changing the score contract.
- **Fairness** — protected attributes (gender, age, marital status, origin,
  ethnicity, disability) are masked before scoring and never drive the score.

## Measured results

Offline evaluation on a synthetic labelled set (6 jobs x 5 candidates, no real
resumes), reproducible with `python3 eval_v04.py`:

| Metric | Hybrid v0.4 | Keyword baseline |
|---|---|---|
| NDCG@10 | 0.9973 | 0.9986 |
| Recall@3 | 1.0 | 1.0 |
| Pairwise accuracy | **0.9216** | 0.8039 |
| Fairness counterfactual max score delta | **0.0** | — |

Details: [docs/results-v0.4.json](docs/results-v0.4.json). Synthetic data only —
treat these as a sanity check, not a production benchmark.

## Other modes

```bash
python3 hr_match.py --selftest        # offline checks, no network (7/7)
python3 hr_match.py --json "Job: backend engineer, 3 years Python/FastAPI. Candidate: 4 years Python, two FastAPI projects."
python3 hr_match.py --batch queries.txt   # one query per line
```

The `--json` / free-text modes call an OpenAI-compatible endpoint for a
structured explanation (score, evidence, gaps, interview questions). The
default endpoint is a free anonymous shared pool and may rate-limit; point it
at your own endpoint for production:

```bash
HR_API_BASE=https://<endpoint>/v1 HR_MODEL=Qwen/Qwen3-32B HR_API_KEY=<key> \
  python3 hr_match.py --json "Job: ... Candidate: ..."
```

Keys are read from environment variables only and never stored in this repo.

## Honest limits

- This is a prompt + tool prototype, **not trained model weights**. Design base
  is Qwen3-32B; the 2026-12-13 trial actually ran on an approximate base
  (OVHcloud anonymous Qwen3.8-27B). We do not claim the design base has run.
- The skill taxonomy is a small hand-curated set; extend `SKILLS` in
  `hybrid.py` for your domain.
- Output is decision support only. Final hiring decisions require human review.

## Feedback — tell us how you use it

Cloned it? We want to hear what worked and what did not:

- **Bug or wrong ranking:** [open an issue](https://github.com/dyqdiandian-create/hr-resume-match/issues/new?template=feedback.yml)
  with your job line, candidate lines, and the output you got.
- **Feature request / skill taxonomy gaps:** same link, pick "feature".
- A star helps other HR teams find it, but an issue with a real example helps more.

## License & author

MIT License — see [LICENSE](LICENSE) and [NOTICE](NOTICE).

**wdd** — designed, trialled, measured and maintained by wdd.
Copyright (c) 2026 wdd. Redistribution must keep the copyright and license
notice and credit the original author. Base-model weights belong to their
owners; this repo contains no weights.
