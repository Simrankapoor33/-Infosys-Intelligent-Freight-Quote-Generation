
# Agentic AI for Maritime Freight Pricing and Route Optimization

> **Codename:** FreightQuote AI\
> **Infosys Springboard Internship --- Batch 1**\
> **Tagline:** An agentic decision-support copilot for an ocean-freight
> brokerage --- grounded routing, pricing, weather, and compliance
> answers.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-red)](https://streamlit.io/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-003B57)](https://www.sqlite.org/)

## 1. Program & Team Context

**Program:** Infosys Springboard Internship --- Batch 1

  Name                        Role / What They Built   GitHub handle
  --------------------------- ------------------------ ---------------------
  **Alakshya Nilesh Salvi**   \[Add contribution\]     \[Add GitHub link\]
  **Simran Kapoor**           \[Add contribution\]     \[Add GitHub link\]
  **Nadendla Padhvika**       \[Add contribution\]     \[Add GitHub link\]
  **S Uday Gowda**            \[Add contribution\]     \[Add GitHub link\]
  **Manuru Deepika**          \[Add contribution\]     \[Add GitHub link\]

**Mentor:** **MohammedSipli**

## 2. Overall Project Explanation

### Problem Statement

Ocean-freight brokers and logistics operations teams need to make
decisions across routing, freight pricing, carrier selection, weather
risk, customs compliance, shipping documents, multilingual SOPs, and
internal knowledge. FreightQuote AI brings these operational areas into
one role-aware intelligence portal.

### Solution

FreightQuote AI is a Streamlit-based multi-agent maritime freight
intelligence portal. It combines SQLite operational data, specialised
analytical agents, route and pricing logic, retrieval tools, document
processing, translation, and an LLM-based copilot. The system routes
questions to the relevant operational data, retrieves grounded facts,
and uses Qwen-based generation for the final response. The application
also provides authentication, OTP password recovery, RBAC,
administration, alerts, knowledge graph, digital twin, anomaly scanning
and PDF/RAG capabilities.

### Key Differentiators

-   **Grounded generation:** answers are based on retrieved
    database/knowledge-base facts.
-   **Transparent ML benchmarking:** multiple models are compared for
    specialised operational tasks.
-   **RBAC:** application modules are controlled by the signed-in role.
-   **Fail-soft LLM path:** Qwen 3B can fall back to a smaller 1.5B
    model.
-   **Operational simulators:** routing, pricing, carrier, weather,
    customs, margin and alert scenarios expose configurable parameters.
-   **Document intelligence:** OCR-style extraction, translation and PDF
    retrieval are included.

## 3. Architecture

![Architecture](docs/architecture-diagram.png)

### 3.1 Data Layer

The notebook creates a local SQLite data store under the configured
runtime data directory. Seed data covers ports, shipments, freight
quotes, carriers, customers, customs/tariffs, weather risks, alerts and
related operational entities.

### 3.2 Reasoning Tools Layer

The nine specialised agents cover routing, pricing, carrier performance,
weather risk, margin optimisation, customs, shipping documents,
translation and PDF RAG.

### 3.3 Orchestration Layer

`intent_router.py` classifies questions into ports, shipments, quotes,
weather, customs, alerts or general intents and retrieves relevant
database facts. The project also contains Haversine-based route
calculations and freight-quote calculation logic.

### 3.4 Generation Layer

The FastAPI model service loads `Qwen/Qwen2.5-3B-Instruct` with 4-bit
NF4 loading when supported and falls back to
`Qwen/Qwen2.5-1.5B-Instruct` when required. The LLM engine uses the
model service to produce grounded responses.

## 4. The 9 Specialised Agents

  ------------------------------------------------------------------------------------------------------------
  Agent            Business function   Data / knowledge    Models / engine                      Main outputs
                                       source                                                   
  ---------------- ------------------- ------------------- ------------------------------------ --------------
  **1. Global      Port congestion,    `ports`             Random Forest, Gradient Boosting,    Folium/map
  Ocean Port &     dwell and                               Decision Tree, Linear/Ridge/Lasso,   view,
  Route            route/fuel analysis                     SVR and other comparative models     bar/scatter
  Intelligence**                                                                                charts, delay
                                                                                                prediction,
                                                                                                sailing
                                                                                                simulator

  **2. Dynamic     Ocean spot pricing  `freight_quotes`    Random Forest Regressor, Gradient    Waterfall,
  Freight Pricing  and quote                               Boosting Regressor, Decision Tree    heatmap,
  & Rate           calculation                             Regressor, Linear Regression and     funnel/bar
  Calculator**                                             comparative models                   analytics,
                                                                                                quote
                                                                                                calculator

  **3. Carrier     Reliability, safety `carriers`          Random Forest Classifier, Gradient   Treemap,
  Performance &    and fleet/capacity                      Boosting Classifier, Decision Tree   scatter,
  Safety Audit**   benchmarking                            Classifier, Logistic Regression, SVC heatmap,
                                                                                                ranking and
                                                                                                capacity
                                                                                                simulator

  **4. Global      Severe-weather risk `weather_risks` +   Random Forest, Gradient Boosting,    Weather map,
  Weather Risk &   at monitored ports  Open-Meteo          Decision Tree, Logistic Regression,  bar/scatter
  Harbor Safety                                            SVC, Linear Regression               analytics,
  Intelligence**                                                                                risk ledger
                                                                                                and rerouting
                                                                                                simulator

  **5. Freight     Margin, revenue and `freight_quotes`    Random Forest Regressor, Gradient    Box plot,
  Margin Optimizer carrier yield                           Boosting Regressor, Decision Tree    heatmap,
  & Profitability  analysis                                Regressor, Linear Regression         histogram,
  Intelligence**                                                                                margin and
                                                                                                yield
                                                                                                analytics

  **6. Customs     Duty, clearance and `customs_tariffs`   Random Forest Classifier, Gradient   Sunburst,
  Intelligence &   regulatory-risk                         Boosting Classifier, Decision Tree   scatter, duty
  HS Code          analysis                                Classifier, Logistic Regression, SVC simulator and
  Compliance**                                                                                  compliance
                                                                                                analysis

  **7. Quote       Shipping-document   `shipments` +       Document processing with             OCR
  Document & Bill  extraction,         uploaded documents  ReportLab/FPDF; notebook also        extraction,
  of Lading        validation and                          includes document-fraud comparison   BoL builder,
  Generator /      generation                                                                   freight quote
  OCR**                                                                                         PDF

  **8. Freight     Multilingual        Built-in maritime   `facebook/nllb-200-distilled-600M`   Translation,
  Document &       freight documents   SOP/glossary                                             batch
  Policy           and SOPs            content                                                  translation,
  Translation                                                                                   SOP
  Engine**                                                                                      translation,
                                                                                                glossary

  **9. Custom PDF  Grounded Q&A over   Uploaded            FAISS + sentence-transformers + BM25 Retrieved
  Knowledge Base & uploaded freight    PDF/TXT/MD +                                             chunks and
  Vector RAG       documents           FAISS/BM25 indexes                                       grounded
  Engine**                                                                                      document
                                                                                                answers
  ------------------------------------------------------------------------------------------------------------

### Supporting operational modules

The notebook also implements: - Real-Time Freight Incident & Alert
Manager / Notifications - Maritime Telemetry Anomaly & Risk Scanner -
Global Ocean Freight Logistics Digital Twin - Freight Knowledge Graph -
Data Feed Center - User Profile - Admin Dashboard - AI Copilot

## 5. Agent Details

### Agent 1 --- Global Ocean Port & Route Intelligence

Provides port congestion/dwell analytics, route intelligence, a
monitored-port network and a 10-parameter vessel sailing/fuel simulator.
The notebook's comparative route table marks Random Forest Regressor as
the optimal model with **R² 0.96 and RMSE 0.4 days**.

### Agent 2 --- Dynamic Freight Pricing Engine

Reads `freight_quotes` and combines rate analytics with a dynamic
spot-quote calculator covering base cost, fuel surcharge,
customs/terminal fees and target margin. The notebook marks Random
Forest Regressor as optimal with **R² 0.97 and RMSE \$65**.

### Agent 3 --- Carrier Performance & Capacity Intelligence

Benchmarks carrier reliability, ratings, SLA/capacity indicators and
allocation scenarios using comparative classification models.

### Agent 4 --- Weather Risk & Harbor Safety

Uses seeded weather-risk records and Open-Meteo context for monitored
ports. It provides weather-risk analytics, map views and vessel/route
rerouting simulation.

### Agent 5 --- Margin Optimizer & Profitability Intelligence

Analyses quote profitability and carrier yield. It provides margin
analytics, yield matrices and configurable profitability scenarios.

### Agent 6 --- Customs Intelligence & HS Code Compliance

Analyses duty rates, clearance risk and regulatory requirements using
`customs_tariffs` and includes an 8-parameter duty simulator.

### Agent 7 --- Digital Bill of Lading & Document OCR Studio

Supports PDF/TXT upload, sample shipping-document extraction, Bill of
Lading construction and document-fraud comparison.

### Agent 8 --- Multilingual Maritime SOP & Document Translation Studio

Uses NLLB-200 distilled 600M and provides real-time translation,
maritime SOP translation, batch translation, glossary and a 20+ language
roster.

### Agent 9 --- PDF SOP & Freight Document RAG Studio

Accepts PDF/TXT/MD documents, extracts and indexes their contents, then
retrieves relevant passages for grounded document Q&A.

## 6. Authentication, OTP & Security

### Authentication Flow

**Sign up → Login → JWT session → Forgot Password → OTP → Security
Question fallback → Password reset**

The notebook implements password hashing, progressive failed-login
lockout, JWT session state, enterprise-role registration, Gmail OTP
recovery, security-question fallback and profile/password management.

OTP credentials are configured through environment variables/Colab
Secrets and must never be committed to the repository.

### RBAC Roles

  -----------------------------------------------------------------------
  Role                                Typical Access
  ----------------------------------- -----------------------------------
  **Admin**                           Full application, Data Feed Center
                                      and Admin Dashboard

  **Operations Manager**              Full operational access + Data Feed
                                      Center, excluding Admin Dashboard

  **Freight Broker**                  Operational agents and AI Copilot;
                                      read-oriented

  **Auditor**                         Read-only operational access plus
                                      oversight/Admin Dashboard
                                      capabilities

  **Customer**                        AI Copilot and selected
                                      customer-facing operational modules
  -----------------------------------------------------------------------

## 7. Admin Dashboard

The Admin Dashboard provides:

-   GPU VRAM and GPU utilisation telemetry
-   Application uptime and LLM status
-   User lifecycle management
-   Role promotion/demotion
-   Account lock/unlock
-   User deletion
-   ML model performance information
-   LLM activity monitoring
-   Alert monitoring
-   SQLite database maintenance/re-seeding

![Admin Dashboard](docs/screenshots/05-admin-dashboard.png)

## 8. Screenshots / Application Preview

The following visuals are included with this README and are aligned to
the UI implemented in the Milestone 4 notebook.

### Login / Authentication

![Login](docs/screenshots/01-login.png)

### Main Maritime Freight Portal

![Dashboard](docs/screenshots/02-dashboard.png)

### Agent 2 --- Dynamic Freight Pricing

![Agent 2](docs/screenshots/03-agent2-spot-quotes.png)

### AI Copilot --- Grounded Question

![AI Copilot](docs/screenshots/04-ai-copilot.png)

### Admin Dashboard

![Admin](docs/screenshots/05-admin-dashboard.png)

## 9. Demo Video

A silent product walkthrough covering the main FreightQuote AI flow: authentication, the main maritime portal, dynamic freight pricing, the AI Copilot, and the 
