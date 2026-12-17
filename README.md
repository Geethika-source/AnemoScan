# AnemoScan

**WHO-guided anemia screening and machine-learning-assisted beta-thalassemia trait screening — research prototype.**

[Open AnemoScan](https://anemoscan.onrender.com) · [GitHub Actions](https://github.com/Geethika-source/AnemoScan/actions)

## Overview

AnemoScan combines complete blood count (CBC) measurements, demographic and clinical context, and optional laboratory markers to provide a provisional anemia screening assessment. A separately trained CatBoost model supports beta-thalassemia trait (BTT) screening in a restricted population. The application performs inference using a saved model; it does not train a model during a patient session or require a generative AI service.

## Screening methodology

- Hemoglobin-based severity screening using the WHO 2024 guideline within the implemented population scope.
- MCV-based morphology assessment, with optional laboratory reference limits.
- Contextual interpretation of ferritin, CRP, transferrin saturation, symptoms and relevant medical history.
- BTT screening using CBC and demographic features, subject to eligibility and feature availability.
- Downloadable PDF assessment with research limitations and suggested next steps.

Inputs include age, sex, pregnancy and trimester where applicable, smoking status, hemoglobin, MCV, RBC count, MCH, MCHC and RDW-CV. Optional inputs include gender, ferritin, CRP, transferrin saturation, symptoms, heavy bleeding, chronic inflammation and kidney disease.

Reference: [WHO guideline on haemoglobin cutoffs to define anaemia in individuals and populations (2024)](https://www.who.int/publications/i/item/9789240088542).

## Architecture

```mermaid
flowchart TD
    U[User] --> F[React web interface]
    A[Android Capacitor WebView] --> F
    F --> B[FastAPI backend]
    B --> C[WHO-guided screening rules]
    B --> M[Eligibility and feature checks]
    M --> T[Saved CatBoost model and Platt calibration]
    B --> L[Clinical context assessment]
    C --> R[Screening result]
    T --> R
    L --> R
    R --> P[ReportLab PDF]
    R --> F
```

| Layer | Technology |
|---|---|
| Web frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI, Pydantic, Uvicorn |
| Machine learning | CatBoost, scikit-learn, pandas, NumPy, joblib |
| PDF reports | ReportLab |
| Android | Capacitor, Android WebView |
| Deployment | Docker, Render |
| QA | Pytest, Selenium, Appium, k6, GitHub Actions |

The current screening endpoints do not require a patient database. The Android application uses a WebView; it is not an offline-native screening engine.

## BTT model evaluation

The model uses RBC count, hemoglobin, MCV, MCH, MCHC, RDW-CV, age and sex. The reported development split contains 7,894 training, 1,974 calibration and 2,467 held-out records. Platt calibration and a decision threshold of approximately 0.019724 were used.

| Held-out metric | Result |
|---|---:|
| Sensitivity | 97.32% |
| Specificity | 86.67% |
| Precision | 25.77% |
| Negative predictive value | 99.85% |
| ROC-AUC | 0.9833 |
| TP / TN / FP / FN | 109 / 2041 / 314 / 3 |

These are reported internal held-out results, not external clinical validation. The comparator is HPLC-normal, not confirmed iron deficiency. Predictive values depend on prevalence. Patient independence across splits and pregnancy eligibility in training have not been verified. The implemented inference scope is ages 18–65, known male/female sex, pregnancy status no, and complete required model features. ML02 remains withheld for research only.

## Run locally

From the repository root, using Python 3.12 and a compatible Node.js 22 release:

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements-production.txt
cd 08_Application\frontend
npm ci
npm run build
cd ..\backend
if not exist static mkdir static
xcopy ..\frontend\dist\* static\ /E /I /Y
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. The trusted model artifact must be present at `07_Model_Validation/HPLC/Final_Model_v1/btt_screening_model.joblib`. Never substitute an untrusted serialized model.

| Endpoint | Purpose |
|---|---|
| GET `/health` | Service and model status |
| GET `/ready` | Model readiness |
| POST `/screen`, `/api/screen` | Screening assessment |
| POST `/report`, `/api/report` | PDF assessment |
| GET `/docs` | Interactive API documentation |

## Quality assurance

Reported local results as of 17 December 2026:

| Suite | Passed | Executed |
|---|---:|---:|
| Backend unit | 41 | 41 |
| API integration | 227 | 227 |
| Selenium | 405 | 405 |
| Appium | 413 | 413 |
| Defensive security tests | 402 | 402 |
| Total | 1,488 | 1,488 |

These suites ran at different development stages. The total excludes repeat runs and performance checks. Final combined CI verification is pending. Security cases are not distinct vulnerabilities or a penetration-testing certification. The completed Appium run exercised the deployed website through Android WebView.

### Performance baseline

Local k6 baseline: 5 peak virtual users, 340 HTTP requests, 510/510 checks passed, zero HTTP request failures, mean request duration 6.02 ms, p95 10.23 ms. All three configured thresholds passed. These measurements describe a short local baseline, not production capacity or clinical performance.

### Security

Local checks included Bandit, Gitleaks, pip-audit, npm audit and Trivy. Identified dependency findings were remediated by updating pip and Vite and applying a targeted tar override. Follow-up npm audit and targeted frontend Trivy scans reported no findings; the Dockerfile health-check finding was corrected. Scanner scope is limited; full image scanning, CI compatibility and broader security verification remain pending. A low-severity Bandit finding for XML escaping was reviewed as a context-specific false positive.

## CI and reporting

Eight workflow configurations cover master QA, Docker CI/CD, unit tests, API tests, Selenium, Appium, security and performance. See the [Actions page](https://github.com/Geethika-source/AnemoScan/actions) for actual run status. Report artifacts are configured for 30-day retention. Consolidated reporting is under development; successful cloud runs, historical dashboard publication, acceptance policy and automated production deployment are not yet verified.

## Android access

The Android debug APK has been built locally. The website is available through the link above. QR access has been prepared separately. A final verified APK release link will be added when published; no native iOS package is claimed.

## Data integrity and privacy

The original project preserved raw inputs as byte-identical copies in the working environment. The original verification procedure is `python scripts/verify_raw.py` from the project root, using a manifest of relative paths, sizes and SHA-256 checksums. This verifies copy integrity, not clinical authenticity. Raw source files may contain personal information or be subject to restricted licences; keep them private and do not redistribute them without authorization. Use synthetic data for automated tests and public QA artifacts. The current availability of the original raw-data verification script and manifest has not been rechecked for this release.

## Clinical limitations

AnemoScan is a research prototype, not a diagnostic device or a substitute for professional medical interpretation. Hemoglobin assessments remain provisional because elevation is not adjusted; smoking adjustment uses the implemented unknown-quantity category. Unsupported populations or incomplete inputs may yield undetermined assessments or no ML prediction. A positive BTT screen requires appropriate confirmatory evaluation. No external clinical validation or regulatory approval is claimed. Do not use this prototype as the sole basis for treatment decisions.
