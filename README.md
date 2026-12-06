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
| Name | Crop Recommendation Dataset (`crop_recommendation.csv`) |
| Filtered Size | 288 rows (Soybean: 154, Sugarcane: 134) |
| Location | `data/crop_recommendation.csv` |
| Domain | Precision agriculture soil and crop nutrient composition |

**Variables and metrics used**

| Variable / Metric | Role | Summary |
|---|---|---|
| Nitrogen (N) | Main nutrient variable | Sample mean ≈ 69.98 (`ddof=1`) |
| Phosphorus (P) | Main nutrient variable | Sample mean ≈ 58.69 (`ddof=1`) |
| Potassium (K) | Main nutrient variable | Sample mean ≈ 101.37 (`ddof=1`) |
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

- Styled Sign In, Register and Sign Out pages with TUP branding (`static/images/TUP.png`)
- Registration with input validation, duplicate-account prevention and readable flash messages
- POST-only logout that ends the session before showing the confirmation page
- A protected research dashboard (`/dashboard`) that redirects unauthenticated requests to login
- A **Refresh Analysis Results** button that regenerates/updates outputs
- Sample statistics computed with `ddof=1`, N:K synergy ratio calculation, 1.5 x IQR outlier flagging (37 flagged) and Pearson correlation (r ≈ -0.0109)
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
│   └── images/TUP.png                  TUP logo asset
├── data/
│   └── crop_recommendation.csv         Dataset (n = 288: Soybean n = 154, Sugarcane n = 134)
├── outputs/
│   ├── static/                         Three static graphs (PNG)
│   └── animations/                     Two playable animations (HTML)
├── Ladrera_TUP-26-1132_IEEE_Paper.pdf  IEEE research paper PDF
├── requirements.txt
├── README.md
└── .gitignore

## Setup (Windows PowerShell)

1. **Open the project folder** in PowerShell.

2. **Create and activate a virtual environment:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   If PowerShell blocks the activation script, run this once and try again:

   PowerShell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

1. Install the dependencies:

PowerShell
pip install -r requirements.txt

2. Configure the secret key (optional local override):

PowerShell
$env:SECRET_KEY="change-me-in-production"

3. Regenerate outputs if needed:

PowerShell
python main.py

4. Initialize the database. No separate step is needed. Launching the app creates the SQLite database automatically if it does not exist yet.

Run the application

PowerShell
python app.py
Open http://127.0.0.1:5000/dashboard in a browser.

1. Use the application
Create an account. Select Register (or Sign up), enter your credentials and submit. Invalid inputs or duplicate accounts show a readable message.

2. Sign in. Select Login (or Sign in) and enter your credentials. A successful sign-in opens /dashboard.

3. Refresh the analysis. On the dashboard, select Refresh Analysis Results to regenerate/update the analysis outputs.

4. Play the animations. Scroll to the animations section and use Play and Pause to inspect the N:K progression and Soybean vs. Sugarcane comparison animations.

5. Sign out. Select Logout. The session ends and redirects to the sign-out/login flow; opening /dashboard while signed out redirects back to login.
You can also run the pipeline directly without launching the web app:

PowerShell
python main.py

