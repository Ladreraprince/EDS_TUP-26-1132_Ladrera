from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation


class NPKAnalyticsPipeline:
    def __init__(self, raw_csv_path: str, output_dir: str = "outputs"):
        self.raw_csv_path = Path(raw_csv_path)
        self.output_dir = Path(output_dir)
        (self.output_dir / "static").mkdir(parents=True, exist_ok=True)
        (self.output_dir / "animations").mkdir(parents=True, exist_ok=True)
        (self.output_dir / "tables").mkdir(parents=True, exist_ok=True)

    # 1. LOAD
    def load_data(self) -> pd.DataFrame:
        required_cols = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall", "crop"]
        if not self.raw_csv_path.exists():
            raise FileNotFoundError(f"Dataset not found: {self.raw_csv_path}")

        df = pd.read_csv(self.raw_csv_path)
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        return df.copy()

    # 2. STANDARDIZE & COMPUTE RATIO
    def standardize_data(self, df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
        out = df.copy()
        num_cols = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
        conversion_failures = {}

        for col in num_cols:
            before_valid = out[col].notna().sum()
            out[col] = pd.to_numeric(out[col], errors="coerce")
            after_valid = out[col].notna().sum()
            conversion_failures[col] = int(before_valid - after_valid)

        out["crop"] = out["crop"].astype(str).str.strip()

        out["n_to_k_ratio"] = np.where(
            out["K"].notna() & (out["K"] != 0) & out["N"].notna(),
            out["N"] / out["K"],
            np.nan,
        )
        return out, conversion_failures

    # 3. UNIQUE FILTER
    def apply_unique_filter(
        self,
        df: pd.DataFrame,
        allowed_crops: list[str] | None = None,
        min_ph: float | None = None,
        max_ph: float | None = None,
    ) -> pd.DataFrame:
        filtered = df.copy()
        if allowed_crops:
            filtered = filtered[filtered["crop"].isin(allowed_crops)]
        if min_ph is not None:
            filtered = filtered[filtered["ph"] >= min_ph]
        if max_ph is not None:
            filtered = filtered[filtered["ph"] <= max_ph]

        filtered = filtered.copy()
        if filtered.empty:
            raise ValueError("Unique filter returned 0 rows. Adjust filter criteria.")
        return filtered

    # 4. CLEAN & FLAG OUTLIERS (IQR rule)
    def clean_and_flag_outliers(self, df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
        raw_count = len(df)
        dupes_removed = int(df.duplicated().sum())
        cleaned = df.drop_duplicates().copy()

        needed = ["N", "P", "K", "n_to_k_ratio", "crop"]
        before_na = len(cleaned)
        cleaned = cleaned.dropna(subset=needed).copy()
        missing_removed = int(before_na - len(cleaned))

        if len(cleaned) < 2:
            raise ValueError("Not enough valid rows remaining after cleaning.")

        outlier_counts = {}
        any_outlier = pd.Series(False, index=cleaned.index)

        for col in ["N", "P", "K", "n_to_k_ratio"]:
            arr = cleaned[col].to_numpy(dtype=float)
            q1, q3 = np.percentile(arr, [25, 75])
            iqr = q3 - q1
            low = q1 - 1.5 * iqr
            high = q3 + 1.5 * iqr
            flags = (cleaned[col] < low) | (cleaned[col] > high)
            cleaned[f"{col}_iqr_outlier"] = flags
            outlier_counts[col] = int(flags.sum())
            any_outlier = any_outlier | flags

        cleaned["any_iqr_outlier"] = any_outlier
        summary = {
            "filtered_rows_in": raw_count,
            "duplicates_removed": dupes_removed,
            "missing_or_invalid_removed": missing_removed,
            "final_rows": len(cleaned),
            "iqr_outlier_flags": outlier_counts,
        }
        return cleaned, summary

    # 5. ANALYZE (Sample stats with ddof=1)
    def analyze_data(
        self,
        df: pd.DataFrame,
        group_a: str,
        group_b: str,
        ddof: int = 1,
    ) -> dict:
        if len(df) <= ddof:
            raise ValueError("Insufficient observations for statistical analysis.")

        group_a_df = df[df["crop"] == group_a]
        group_b_df = df[df["crop"] == group_b]
        if len(group_a_df) <= ddof or len(group_b_df) <= ddof:
            raise ValueError("Insufficient observations per group for statistical analysis.")

        metrics = {}
        for col in ["N", "P", "K", "n_to_k_ratio"]:
            arr = df[col].dropna().to_numpy(dtype=float)
            mean_v = float(np.mean(arr))
            med_v = float(np.median(arr))
            std_v = float(np.std(arr, ddof=ddof))
            var_v = float(np.var(arr, ddof=ddof))
            q1, q3 = np.percentile(arr, [25, 75])
            iqr_v = float(q3 - q1)
            rng_v = float(np.max(arr) - np.min(arr))

            centered = arr - mean_v
            m2 = np.mean(centered ** 2)
            m3 = np.mean(centered ** 3)
            skew_v = float(m3 / (m2 ** 1.5)) if m2 > 0 else 0.0

            metrics[col] = {
                "count": int(len(arr)),
                "mean": mean_v,
                "median": med_v,
                "std": std_v,
                "variance": var_v,
                "iqr": iqr_v,
                "range": rng_v,
                "skewness": skew_v,
            }

        n_arr = df["N"].to_numpy(dtype=float)
        p_arr = df["P"].to_numpy(dtype=float)
        if np.std(n_arr, ddof=ddof) > 0 and np.std(p_arr, ddof=ddof) > 0:
            r_np = float(np.corrcoef(n_arr, p_arr)[0, 1])
        else:
            r_np = None

        comparison = {}
        for grp, grp_df in [(group_a, group_a_df), (group_b, group_b_df)]:
            n_sub = grp_df["N"].to_numpy(dtype=float)
            r_sub = grp_df["n_to_k_ratio"].to_numpy(dtype=float)
            comparison[grp] = {
                "n_observations": int(len(grp_df)),
                "N_mean": float(np.mean(n_sub)),
                "N_median": float(np.median(n_sub)),
                "N_std": float(np.std(n_sub, ddof=ddof)),
                "n_to_k_ratio_mean": float(np.mean(r_sub)),
                "n_to_k_ratio_median": float(np.median(r_sub)),
                "n_to_k_ratio_std": float(np.std(r_sub, ddof=ddof)),
            }

        return {
            "ddof": ddof,
            "variables": metrics,
            "pearson_r_N_vs_P": r_np,
            "comparison_groups": comparison,
        }

    # 6 & 8. VISUALIZE & EXPORT
    def generate_outputs(self, df: pd.DataFrame, group_a: str, group_b: str) -> dict:
        # Static 1: Histogram of N
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.hist(df["N"], bins=20, edgecolor="black", alpha=0.8)
        ax.set_title("Distribution of Nitrogen (N)")
        ax.set_xlabel("Nitrogen (N)")
        ax.set_ylabel("Count")
        fig.tight_layout()
        p1 = self.output_dir / "static" / "static_1_n_hist.png"
        fig.savefig(p1, dpi=200)
        plt.close(fig)

        # Static 2: Boxplot of N:K Ratio across comparison groups
        sub_cmp = df[df["crop"].isin([group_a, group_b])]
        data_boxes = [
            sub_cmp[sub_cmp["crop"] == group_a]["n_to_k_ratio"].to_numpy(dtype=float),
            sub_cmp[sub_cmp["crop"] == group_b]["n_to_k_ratio"].to_numpy(dtype=float),
        ]
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.boxplot(data_boxes, tick_labels=[group_a, group_b])
        ax.set_title(f"N:K Ratio Comparison ({group_a} vs. {group_b})")
        ax.set_xlabel("Crop Group")
        ax.set_ylabel("N / K Ratio")
        fig.tight_layout()
        p2 = self.output_dir / "static" / "static_2_ratio_boxplot.png"
        fig.savefig(p2, dpi=200)
        plt.close(fig)

        # Static 3: Scatter plot of N vs. P
        fig, ax = plt.subplots(figsize=(7, 4))
        for grp in [group_a, group_b]:
            g_df = df[df["crop"] == grp]
            ax.scatter(g_df["N"], g_df["P"], label=grp, alpha=0.75)
        ax.set_title("Phosphorus (P) vs. Nitrogen (N)")
        ax.set_xlabel("Nitrogen (N)")
        ax.set_ylabel("Phosphorus (P)")
        ax.legend(title="Crop")
        fig.tight_layout()
        p3 = self.output_dir / "static" / "static_3_np_scatter.png"
        fig.savefig(p3, dpi=200)
        plt.close(fig)

        # Animation 1: Cumulative N:K ratio progression
        anim_df = df.head(min(len(df), 100)).reset_index(drop=True)
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.set_xlim(0, len(anim_df))
        y_min = float(anim_df["n_to_k_ratio"].min())
        y_max = float(anim_df["n_to_k_ratio"].max())
        pad = max((y_max - y_min) * 0.1, 0.5)
        ax.set_ylim(y_min - pad, y_max + pad)
        ax.set_title(f"Cumulative N:K Ratio (First {len(anim_df)} Filtered Samples)")
        ax.set_xlabel("Sample Index (Subset Order)")
        ax.set_ylabel("N / K Ratio")
        (line,) = ax.plot([], [], lw=2)

        def update_1(frame):
            x = np.arange(frame + 1)
            y = anim_df["n_to_k_ratio"].iloc[: frame + 1].to_numpy(dtype=float)
            line.set_data(x, y)
            return (line,)

        anim1 = FuncAnimation(fig, update_1, frames=len(anim_df), interval=80, blit=True)
        anim1_path = self.output_dir / "animations" / "anim_1_nk_progression.html"
        anim1.save(anim1_path, writer="html")
        plt.close(fig)

        # Animation 2: Stepwise mean N:K ratio comparison across groups
        grp_a_vals = df[df["crop"] == group_a]["n_to_k_ratio"].to_numpy(dtype=float)
        grp_b_vals = df[df["crop"] == group_b]["n_to_k_ratio"].to_numpy(dtype=float)
        steps = max(2, min(len(grp_a_vals), len(grp_b_vals), 50))

        fig2, ax2 = plt.subplots(figsize=(7, 4))
        y2_min = float(min(np.min(grp_a_vals), np.min(grp_b_vals)))
        y2_max = float(max(np.max(grp_a_vals), np.max(grp_b_vals)))
        pad2 = max((y2_max - y2_min) * 0.15, 0.5)
        ax2.set_xlim(-0.5, 1.5)
        ax2.set_ylim(y2_min - pad2, y2_max + pad2)
        ax2.set_xticks([0, 1])
        ax2.set_xticklabels([group_a, group_b])
        ax2.set_ylabel("Running Mean N / K Ratio")
        bars = ax2.bar([0, 1], [0.0, 0.0], width=0.5)
        title_txt = ax2.set_title(f"Running Mean N:K Ratio (Step 1/{steps})")
        fig2.tight_layout()

        def update_2(frame):
            k_a = max(1, int(np.ceil((frame + 1) * len(grp_a_vals) / steps)))
            k_b = max(1, int(np.ceil((frame + 1) * len(grp_b_vals) / steps)))
            mean_a = float(np.mean(grp_a_vals[:k_a]))
            mean_b = float(np.mean(grp_b_vals[:k_b]))
            bars[0].set_height(mean_a)
            bars[1].set_height(mean_b)
            title_txt.set_text(f"Running Mean N:K Ratio (Step {frame + 1}/{steps})")
            return (*bars, title_txt)

        anim2 = FuncAnimation(fig2, update_2, frames=steps, interval=140, blit=False)
        anim2_path = self.output_dir / "animations" / "anim_2_group_comparison.html"
        anim2.save(anim2_path, writer="html")
        plt.close(fig2)

        return {
            "static_1": str(p1),
            "static_2": str(p2),
            "static_3": str(p3),
            "anim_1_html": str(anim1_path),
            "anim_2_html": str(anim2_path),
        }

    def run(
        self,
        group_a: str,
        group_b: str,
        allowed_crops: list[str] | None = None,
        min_ph: float | None = None,
        max_ph: float | None = None,
    ) -> dict:
        raw_df = self.load_data()
        std_df, conv_failures = self.standardize_data(raw_df)
        filt_df = self.apply_unique_filter(std_df, allowed_crops, min_ph, max_ph)
        clean_df, clean_summary = self.clean_and_flag_outliers(filt_df)
        stats = self.analyze_data(clean_df, group_a, group_b, ddof=1)
        artifacts = self.generate_outputs(clean_df, group_a, group_b)

        clean_df.to_csv(self.output_dir / "tables" / "cleaned_subset.csv", index=False)
        pd.DataFrame.from_dict(stats["variables"], orient="index").to_csv(
            self.output_dir / "tables" / "summary_metrics.csv", index_label="variable"
        )

        report = {
            "conversion_failures": conv_failures,
            "cleaning_summary": clean_summary,
            "statistics": stats,
            "artifacts": artifacts,
        }
        (self.output_dir / "tables" / "results.json").write_text(
            json.dumps(report, indent=2), encoding="utf-8"
        )
        return report