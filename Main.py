import importlib
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

NPKAnalyticsPipeline = getattr(
    importlib.import_module("analysis.pipeline"),
    "NPKAnalyticsPipeline",
)

if __name__ == "__main__":
    pipeline = NPKAnalyticsPipeline("data/Crop_recommendation.csv")
    output = pipeline.run(
        group_a="Soybean",
        group_b="Sugarcane",
        allowed_crops=["Soybean", "Sugarcane"],
    )
    print("Done! Final rows:", output["cleaning_summary"]["final_rows"])
    print("N vs P correlation:", output["statistics"]["pearson_r_N_vs_P"])