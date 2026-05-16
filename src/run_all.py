"""Orchestrator — runs all three experiments end-to-end."""
import experiment1_ml_vs_fl
import experiment2_fl_vs_dp
import experiment3_noise_sweep

if __name__ == "__main__":
    print("\n############ EXPERIMENT 1: ML vs FL ############")
    experiment1_ml_vs_fl.main()
    print("\n############ EXPERIMENT 2: FL vs FL+DP ############")
    experiment2_fl_vs_dp.main()
    print("\n############ EXPERIMENT 3: Noise sweep ############")
    experiment3_noise_sweep.main()
    print("\nAll experiments done. See tasks/results/")
