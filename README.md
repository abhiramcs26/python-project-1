# Project 03: Century-Scale Kerala Monsoon Shift & Standardized Precipitation Indexer

## 1. Project Overview & Domain Context
- **Institution:** Digital University Kerala
- **Programme:** M.Tech Artificial Intelligence
- **Course:** Programming in Python
- **Course Code:** M4010104 / M4020104
- **Instructor:** Dr. Sunil TT
- **Dataset:** [Rainfall in Kerala (1901–2017)](https://www.kaggle.com/datasets/ggopinathan/rainfall-in-kerala-from-19012017)
- **Study Period:** 1901–2017

## 2. System Architecture & Pipeline Design
```mermaid
flowchart TD
    A[Raw Rainfall Dataset] --> B[Data Ingestion]
    B --> C[Data Validation and Cleaning]
    C --> D[Processed CSV]
    C --> E[Audit Log]
    D --> F[Statistical Analysis]
    F --> G[Data Visualization]
    G --> H[Static Graphs]
    G --> I[Interactive Dashboard]
```

## 3. Installation & Environment Setup
### 3.1 Clone the Repository

```bash
git clone https://github.com/abhiramcs26/python-project-1.git
cd python-project-1
```

### 3.2 Create a Virtual Environment

```bash
python -m venv venv
```

### 3.3 Activate the Virtual Environment

**Windows (PowerShell):**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 3.4 Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 3.5 Verify Dependencies

```bash
python -m pip check
```
## 4. Execution Instructions
### 4.1 Data Ingestion

```bash
python src/ingestion/ingestion.py
```

### 4.2 Statistical Analysis

```bash
python src/analysis/analyzer.py
```

### 4.3 Data Visualization

```bash
python src/visualization/visualizer.py
```

### 4.4 Running the Development Notebook

```bash
jupyter notebook "notebooks/data and visualisation/understandingdata.ipynb"
```

### 4.5 Viewing the Interactive Dashboard

Open the following file in a web browser:

reports/interactive_dashboard.html
## 5. Key Analytical & Statistical Findings (Q1–Q12 Summary)
| Question | Analysis | Result |
|---|---|---|
| Q1 | Data Validation | Year range: 1901–2017 |
| Q2 | Data Curation | Clean CSV and audit log |
| Q3 | SPI Analysis | MonsoonEpochAnalyzer class |
| Q4 | Seasonal Aggregation | Annual and SW rainfall verification |
| Q5 | Anomaly Detection | Flood and drought year identification |
| Q6 | Linear Regression | June rainfall trend |
| Q7 | Rolling Analysis | 10-year rolling mean and standard deviation |
| Q8 | Epoch Analysis | Mean, standard deviation and CV |
| Q9 | Monthly Reshaping | Top five wettest months |
| Q10 | Matplotlib | Rainfall anomaly and rolling envelope |
| Q11 | Seaborn | Heatmap and seasonal distributions |
| Q12 | Plotly | Interactive rainfall dashboard |
## 6. Standalone Interactive Visualizations
### 6.1 Primary Rainfall Envelope

![Primary Rainfall Envelope](reports/figures/primary_envelope.png)

### 6.2 Correlation Heatmap

![Correlation Heatmap](reports/figures/correlation_heatmap.png)

### 6.3 Distribution Regimes

![Distribution Regimes](reports/figures/distribution_regimes.png)
### 6.4 Interactive Rainfall Dashboard

- **Technology:** Plotly
- **Format:** HTML
- **File Location:** `reports/interactive_dashboard.html`

[View Interactive Dashboard](reports/interactive_dashboard.html)
## 7. Contributor Git Commit & Pull Request Log Table
## 7. Contributor Git Commit & Pull Request Log Table

| Contributor Name | GitHub Handle | Assigned Module / Tasks | Verified Commit Hash Range | Merged Pull Request |
| :--- | :--- | :--- | :--- | :--- |
| Abhiram M D | @abhiramcs26, @abmd4694-del | Q1, Q2, Q7, Q8, Q9 and README documentation | `d0090d4` – `62cb713` | Pending verification |
| Saurav S | @sauravcs26-svg | Q3, Q4, Q5, Q6 – OOP, NumPy analysis and regression | `1b7b7fc` – `3596715` | Pending verification |
| Sayandh Raj | @sayandh, @sayandhtestacc, @sayandhsr | Q10, Q11, Q12 – Visualization, dashboard, development notebook, project structure and additional Q9 implementation | `b7ec400` – `189d3fc` | #1, #4 (DVD branch) |