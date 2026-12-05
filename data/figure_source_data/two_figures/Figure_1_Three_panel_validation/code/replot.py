from pathlib import Path
import plot_k1000_validation as plot
ROOT = Path(__file__).resolve().parents[1]
plot.OUTPUT = ROOT / "figures/reproduced"
plot.OUTPUT.mkdir(parents=True, exist_ok=True)
plot.CULTURAL_OUTPUT = ROOT / "raw_data/source_tables/cultural_validation"
plot.DIRECT_OUTPUT = ROOT / "raw_data/source_tables/direct_tie_layer_validation"
plot.MORPH_OUTPUT = ROOT / "raw_data/source_tables/morphology_concordance_validation"
plot.CI_FILE = plot.CULTURAL_OUTPUT / "city_pair_ci.csv"
plot.HISTORICAL = ROOT / "raw_data/historical_city_connection_layers_138x138.xlsx"
plot.combined_cultural_direct_morphology_figure()
