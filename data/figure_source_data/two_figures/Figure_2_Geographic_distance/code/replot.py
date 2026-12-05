from pathlib import Path
import plot_geographic_baseline as plot
ROOT = Path(__file__).resolve().parents[1]
plot.DATA_OUTPUT = ROOT / "raw_data/source_tables/geographic_baseline_validation"
plot.IMAGE_OUTPUT = ROOT / "figures/reproduced"
plot.CI_FILE = ROOT / "raw_data/source_tables/cultural_validation/city_pair_ci.csv"
plot.CITY_FILE = ROOT / "raw_data/source_tables/cultural_validation/city_country_mapping.csv"
plot.main()
