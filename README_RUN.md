# How to run

```bash
cd /home/tnl3kor/deepika-thesis
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cd src
python run_all.py                 # runs all three experiments
# or individually:
python experiment1_ml_vs_fl.py
python experiment2_fl_vs_dp.py
python experiment3_noise_sweep.py
```

Outputs: `tasks/results/exp1_ml_vs_fl/`, `tasks/results/exp2_fl_vs_dp/`, `tasks/results/exp3_noise_sweep/`
(metrics.csv + PNG plots in each).

## Notes
- `tensorflow-federated==0.75.0` requires `tensorflow==2.14.1` — pin as in `requirements.txt`.
- First run of TFF is slow (graph tracing). Subsequent rounds are fast.
- SMOTE is applied to TRAINING data only. Test set is untouched (real class distribution).
- DP mechanism: server-side Gaussian via `tff.learning.dp_aggregator` (clips then adds noise).
- ε computed with the RDP accountant (`dp_accounting`) over 50 Gaussian steps at δ=1e-5.
