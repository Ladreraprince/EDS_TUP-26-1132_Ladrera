# AGR-03: NPK Synergy Ratios in Precision Agriculture (Soybean vs. Sugarcane)

**Student:** Prince Marwel S. Ladrera (`TUP-26-1132`)  
**Program & Section:** BS Electronics Engineering — `BSECE-1C`  
**Institution:** Technological University of the Philippines — Manila  
**Topic ID:** `AGR-03`  
**Repository:** [Ladreraprince/EDS_TUP-26-1132_Ladrera](https://github.com/Ladreraprince/EDS_TUP-26-1132_Ladrera)

---

## Overview

This repository contains the end-to-end Engineering Data Analytics pipeline, interactive Flask web application, diagnostic visualizations, and IEEE conference research manuscript (`Ladrera_TUP-26-1132_IEEE_Paper.pdf`) evaluating Nitrogen-Phosphorus-Potassium (NPK) nutrient synergy ratios between **Soybean** ($n = 154$) and **Sugarcane** ($n = 134$) across $n = 288$ soil samples.

---

## Key Statistical Findings (`ddof = 1`)

| Metric / Feature | Value / Finding | Notes |
|---|---|---|
| **Filtered Sample Size ($n$)** | `288` | `Soybean` ($n = 154$) vs. `Sugarcane` ($n = 134$) |
| **Nitrogen ($N$) Mean** | `69.98` | Sample standard deviation computed with `ddof = 1` |
| **Phosphorus ($P$) Mean** | `58.69` | Sample standard deviation computed with `ddof = 1` |
| **Potassium ($K$) Mean** | `101.37` | High variance driven by crop-specific potash demand |
| **N:K Ratio Mean** | `2.55` | `37` observations flagged via $1.5 \times \text{IQR}$ rule |
| **N–P Pearson Correlation ($r$)** | `-0.0109` | Near-zero linear coupling between $N$ and $P$ |

---

## Project Architecture

```text
EDS_TUP-26-1132_Ladrera/
├── analysis/                          # Modular data cleaning, statistical & visualization scripts
├── data/
│   └── crop_recommendation.csv        # Source agricultural soil & nutrient dataset
├── outputs/
│   ├── animations/
│   │   ├── anim_1_nk_progression.html # Interactive N:K progression animation
│   │   └── anim_2_group_comparison.html # Interactive Soybean vs. Sugarcane comparison
│   └── static/
│       ├── static_1_n_hist.png        # Nitrogen distribution histogram
│       ├── static_2_ratio_boxplot.png # N:K ratio & IQR outlier boxplot
│       └── static_3_np_scatter.png    # Nitrogen vs. Phosphorus scatter plot
├── static/
│   ├── css/style.css                  # Application styling
│   └── images/TUP.png                 # Institutional header emblem
├── templates/
│   ├── base.html                      # Shared layout and navigation
│   ├── login.html                     # User authentication view
│   ├── register.html                  # Account registration view
│   ├── dashboard.html                 # Protected AGR-03 analytics & visualization dashboard
│   └── logout.html                    # Session termination confirmation
├── app.py                             # Flask server, authentication, and protected routes
├── main.py                            # Standalone analytics & output generation pipeline
├── requirements.txt                   # Python dependencies
├── Ladrera_TUP-26-1132_IEEE_Paper.pdf # Expanded IEEE conference paper
└── README.md                          # Project documentation