# NEXUS-AI
### Connecting Data, Empowering Intelligence, Accelerating Digital Growth

**AI-Powered Business Intelligence Platform for Integrated Customer Intelligence and Digital Ecosystem Optimization**

![Project Status](https://img.shields.io/badge/Status-Development-blue)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-TypeScript-61DAFB?logo=react&logoColor=black)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white)
![Machine Learning](https://img.shields.io/badge/AI-Machine%20Learning-purple)

---

## Overview

**NEXUS-AI** is an AI-powered Business Intelligence Platform designed to transform fragmented business data into actionable insights and intelligent business decisions.

Developed as a proposed solution for **PT Digdaya Duta Digital**, NEXUS-AI aims to integrate customer intelligence, predictive analytics, personalized recommendations, campaign measurement, and budget optimization across two digital products:

- **DramaHits** — A short-drama streaming platform featuring vertical video content.
- **PasarGames** — A digital marketplace for game top-ups and gaming vouchers.

By combining Machine Learning, Explainable AI, and Business Intelligence, NEXUS-AI provides an integrated approach to understanding customer behavior, improving engagement, optimizing marketing effectiveness, and supporting sustainable digital growth.

## The Problem

Digital businesses often operate with fragmented customer data, disconnected marketing activities, and limited visibility into customer behavior across different platforms.

These challenges can lead to:

- Fragmented customer identities and data.
- Limited customer journey visibility.
- Ineffective customer personalization.
- Difficulty predicting customer churn.
- Unmeasured marketing campaign effectiveness.
- Inefficient budget allocation.
- Increased transaction and operational risks.

NEXUS-AI addresses these challenges through an integrated, data-driven intelligence platform.

## Key Features

### 1. Unified Customer Intelligence

Integrates customer activity from DramaHits and PasarGames into a unified analytical view.

Features:
- Customer 360° profile.
- Cross-product customer activity.
- Customer segmentation.
- Engagement scoring.
- Customer journey analysis.
- Privacy-conscious identity resolution.

### 2. Predictive Analytics — XGBoost

Uses XGBoost machine learning models to predict customer behavior.

Prediction capabilities:
- Customer Activation Prediction.
- Customer Churn Prediction.
- Checkout Propensity Prediction.

Model explainability is supported through **SHAP (SHapley Additive exPlanations)** to identify the features contributing to individual predictions.

### 3. Personalized Recommendation Engine

Uses Collaborative Filtering to generate personalized recommendations.

Separate recommendation systems are designed for:

- DramaHits content recommendations.
- PasarGames product recommendations.

Includes similarity-based recommendations, interaction analysis, and cold-start fallback strategies.

### 4. Campaign Intelligence

Measures marketing campaign effectiveness through:

- Treatment-control comparison.
- Incremental conversion analysis.
- Incremental revenue estimation.
- Incremental ROAS.
- Campaign performance monitoring.

### 5. Intelligent Budget Optimization

Uses mathematical optimization to recommend marketing budget allocation based on expected incremental contribution, campaign performance, and business constraints.

### 6. Fraud and Transaction Monitoring

Monitors suspicious transaction patterns through rule-based detection and optional anomaly detection.

Features:
- Transaction monitoring.
- Risk scoring.
- Suspicious activity alerts.
- Fraud investigation workflow.
- Human-in-the-loop review.

### 7. Executive Intelligence Dashboard

Provides management with a centralized business intelligence interface.

Key indicators include:
- Monthly Active Users.
- Activation Rate.
- Week-4 Retention.
- Checkout Conversion.
- Gross Merchandise Value (GMV).
- Customer Churn Risk.
- Marketing ROI.
- Transaction Risk.

### 8. Privacy and AI Governance

Implements privacy-conscious data management and responsible AI principles.

Includes:
- Role-Based Access Control.
- Data pseudonymization.
- Access audit logs.
- Data minimization.
- Human oversight.
- Model monitoring.

The design considers Indonesia's Personal Data Protection Law (UU No. 27 Tahun 2022).

---

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, TypeScript, Vite |
| UI Framework | Tailwind CSS, Shadcn/UI |
| Data Visualization | Recharts |
| Backend | Python, FastAPI |
| Database | PostgreSQL / SQLite |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, XGBoost |
| Explainable AI | SHAP |
| Recommendation System | Collaborative Filtering |
| Optimization | SciPy |
| API Communication | REST API |
| Deployment | Docker, Docker Compose |

## System Architecture

```mermaid
flowchart TD
    A["DramaHits Data"] --> C["Data Integration Layer"]
    B["PasarGames Data"] --> C
    D["CBN Fiber Data<br/>(If Authorized)"] --> C

    C --> E["Unified Customer Intelligence"]
    E --> F["Data Processing & Feature Engineering"]

    F --> G["XGBoost Predictive Analytics"]
    F --> H["Collaborative Filtering"]
    F --> I["Campaign Incrementality"]
    F --> J["Fraud Detection"]

    G --> K["Business Intelligence Layer"]
    H --> K
    I --> K
    J --> K

    K --> L["Budget Optimization"]
    K --> M["Executive Intelligence Dashboard"]
```

## Project Structure

```text
nexus-ai/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── layouts/
│   │   ├── services/
│   │   └── utils/
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── database/
│   │   └── ml/
│   └── requirements.txt
│
├── data/
│   ├── synthetic/
│   ├── processed/
│   └── models/
│
├── scripts/
├── docs/
├── tests/
├── docker-compose.yml
├── .env.example
├── README.md
└── .gitignore
```

## Installation and Setup

### Prerequisites

Make sure the following tools are installed:

- Python 3.11+
- Node.js 20+
- npm
- Git
- PostgreSQL (optional when using SQLite)
- Docker (optional)

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/nexus-ai-business-intelligence.git

cd nexus-ai-business-intelligence
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Backend Setup

```bash
cd backend

python -m venv .venv
```

Activate the environment.

Windows:

```bash
.venv\Scripts\activate
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend API:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/docs
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

Frontend:

```text
http://localhost:5173
```

### 4. Environment Configuration

Create a `.env` file using `.env.example` as a reference.

Configure database connections and application settings according to the local environment.

Never commit real credentials or sensitive configuration values.

### 5. Generate Demonstration Data

If the project includes the synthetic data generator:

```bash
python scripts/generate_demo_data.py
```

Initialize the database and train models using the scripts documented in the project.

**Important:** Demonstration datasets are synthetic and do not represent actual internal company data from PT Digdaya Duta Digital.

---

## Machine Learning Methodology

| Business Objective | Algorithm / Method |
|---|---|
| Activation Prediction | XGBoost |
| Churn Prediction | XGBoost |
| Checkout Propensity | XGBoost |
| Model Explainability | SHAP |
| Content Recommendation | Collaborative Filtering |
| Product Recommendation | Collaborative Filtering |
| Campaign Effectiveness | Treatment-Control Analysis |
| Budget Allocation | Mathematical Optimization |
| Anomaly Detection | Rule-Based Detection / Isolation Forest |

Model performance must be evaluated using appropriate validation datasets and metrics, including Accuracy, Precision, Recall, F1-score, and ROC-AUC where applicable.

No model performance is assumed without actual experimental validation.

## Privacy and Responsible AI

NEXUS-AI is designed with privacy and responsible AI considerations.

Key principles:

- Data minimization.
- Pseudonymization.
- Appropriate authorization and lawful data processing.
- Explainable predictions.
- Human-in-the-loop decision-making.
- Model monitoring.
- Responsible data governance.

The platform is designed with reference to Indonesia's UU No. 27 Tahun 2022 concerning Personal Data Protection.

## Development Roadmap

| Phase | Development Focus |
|---|---|
| Phase 1 | Core Dashboard and Unified Customer Intelligence |
| Phase 2 | XGBoost Predictive Analytics and SHAP |
| Phase 3 | Collaborative Filtering Recommendation Engine |
| Phase 4 | Campaign Intelligence and Incrementality |
| Phase 5 | Intelligent Budget Optimization |
| Phase 6 | Fraud Monitoring and AI Governance |
| Phase 7 | Testing, Optimization, and Deployment |

## Project Status

NEXUS-AI is being developed as an AI-powered business intelligence solution.

Some modules may be under development or may require demonstration datasets before they can be fully evaluated.

Refer to the project documentation for implementation status, testing results, and known limitations.

## Disclaimer

This project is a proposed technology solution developed for the DIG IN HIMSISFO 2026: PRISM competition case study.

All synthetic datasets, simulated transactions, and demonstration metrics must be distinguished from actual company data.

The platform does not claim to represent the internal systems, actual financial performance, or proprietary customer information of PT Digdaya Duta Digital.

## License

Specify the applicable license before distributing or reusing this project.

## Acknowledgements

Developed for **DIG IN HIMSISFO 2026: PRISM**.

**NEXUS-AI — Connecting Data, Empowering Intelligence, Accelerating Digital Growth.**
