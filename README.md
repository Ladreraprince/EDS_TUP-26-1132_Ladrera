# AGR-03 NPK Synergy Ratios Analytics

**Statistical Analysis of Nitrogen, Phosphorus, and Potassium Synergy in Soybean vs. Sugarcane**

- **Topic ID:** AGR-03, NPK Synergy Ratios
- **Course:** Computer Programming 1 / Engineering Data Science, Final Project (Engineering Data Analytics Web Application)
- **Author:** Prince Marwel S. Ladrera, TUP-26-1132, BSECE-1C, Technological University of the Philippines Manila
- **Repository:** https://github.com/Ladreraprince/EDS_TUP-26-1132_Ladrera

A Flask web application that lets a registered user sign in, open a protected research dashboard, refresh analysis results, and view statistics, three static graphs and two playable data animations for the AGR-03 research topic.

## Dataset

| Item | Detail |
|---|---|
| Source File | `crop_recommendation.csv` (located under `data/`) |
| Filtered Sample Size | 288 rows (154 Soybean, 134 Sugarcane) |
| Domain | Precision agriculture crop soil and nutrient composition |

**Variables and key metrics**

| Variable / Metric | Role | Summary |
|---|---|---|
| Nitrogen (N) | Nutrient variable | Sample mean ≈ 69.98 (`ddof=1`) |
| Phosphorus (P) | Nutrient variable | Sample mean ≈ 58.69 (`ddof=1`) |
| Potassium (K) | Nutrient variable | Sample mean ≈ 101.37 (`ddof=1`) |
| N:K ratio | Derived synergy ratio | Mean ≈ 2.55, 37 outliers flagged via 1.5 x IQR |
| N-P correlation | Bivariate relationship | Pearson r ≈ -0.0109 |

**Comparison groups:** Soybean (n = 154) versus Sugarcane (n = 134).

## Components retained from Laboratory Activity 10

- `app.py` as the Flask entry point with routes and session management
- SQLite database integration for persistent user accounts
- Authentication flow with sign in, registration and protected routes
- Form validation and password hashing
- The shared `base.html` layout with navigation

## New features in the final project

- Styled Sign In, Register and Sign Out pages
- Registration with input validation, duplicate-account prevention and readable flash messages
- POST-only logout that ends the session before showing the confirmation page
- A protected research dashboard (`/dashboard`) that redirects unauthenticated requests to login
- A **Refresh Analysis Results** control that updates analysis outputs
- Sample statistics (`ddof=1`), N:K synergy ratio calculation, 1.5 x IQR outlier flagging (37 flagged) and Pearson correlation (r ≈ -0.0109)
- Three static graphs and two playable HTML animations with Play/Pause controls
- Expanded IEEE research paper PDF (`Ladrera_TUP-26-1132_IEEE_Paper.pdf`)

## Project structure

EDS_TUP-26-1132_Ladrera/
├── app.py                              Flask entry point and routes
├── main.py                             Pipeline script for generating outputs
├── analysis/                           Data cleaning, statistical and plotting modules
├── templates/                          base.html, login.html, register.html, dashboard.html, logout.html
├── static/
│   ├── css/style.css                   Stylesheet
│   └── images/TUP.png                  TUP logo
├── data/
│   └── crop_recommendation.csv         Filtered agricultural dataset (n = 288)
├── outputs/
│   ├── static/                         Three static graphs (PNG)
│   └── animations/                     Two animations (HTML)
├── Ladrera_TUP-26-1132_IEEE_Paper.pdf  IEEE research paper PDF
├── requirements.txt
├── README.md
└── .gitignore


## Setup (Windows PowerShell)

1. **Open the project folder** in PowerShell.

2. **Activate your virtual environment and install dependencies:**
   ```powershell
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
If PowerShell blocks the activation script, run this once and try again:

PowerShell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
Optional secret key:

PowerShell
$env:SECRET_KEY='change-me-in-production'
Regenerate outputs if needed:

PowerShell
python main.py
Initialize the database. No separate step is needed. Launching the app creates the SQLite database if it is not already present.

Run the application
PowerShell
python app.py
Open http://127.0.0.1:5000/dashboard in a browser.

Use the application
Register or sign in. Create an account or sign in with existing credentials to reach /dashboard.

Inspect statistics and visuals. Review the n = 288 sample summary (Soybean n = 154, Sugarcane n = 134), three static graphs and two animations.

Control animations and refresh results. Use Play and Pause on the animations, or select Refresh Analysis Results to update outputs.

Sign out. Select Logout to end the session. After that, opening /dashboard directly sends you back to the login page.

Calculation conventions
Variance and standard deviation are sample statistics (ddof=1).

Outliers follow the 1.5 x IQR rule and are flagged (37 flagged on the N:K ratio).

Linear correlation between N and P is computed using Pearson r (r ≈ -0.0109).

Known limitations
Correlations and nutrient ratio differences show association, not agronomic causality across all soil or climate conditions.

The application is configured for local demonstration rather than hardened production deployment.

Acknowledgements
Authentication, database and form foundation: Laboratory Activity 10, TUP Manila.

Libraries: Flask, Flask-SQLAlchemy, NumPy, pandas and visualization packages listed in requirements.txt.
