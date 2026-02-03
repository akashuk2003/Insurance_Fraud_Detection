# 🔍 Insurance Fraud Detection System

A comprehensive Django-based web application for detecting and investigating potentially fraudulent insurance claims using machine learning and rule-based analysis.

## 📋 Overview

This system provides an end-to-end solution for insurance claim management with advanced fraud detection capabilities. It combines traditional rule-based detection with machine learning models to identify suspicious claims and facilitate investigations.

## ✨ Features

### 🎯 Core Functionality
- **Claim Management** - Submit, track, and manage insurance claims (Auto, Health, Property, Life)
- **Multi-Stage Fraud Detection** - Rule-based analysis, ML probability scoring, image analysis, and document verification
- **Investigation Workflow** - Assign investigators, track progress, add notes, and resolve cases
- **Analytics Dashboard** - Visualize fraud patterns and system statistics

### 🤖 Machine Learning Pipeline
- **Logistic Regression** - Baseline classification model
- **Random Forest** - Ensemble model for robust predictions
- **XGBoost** - Gradient boosting for high accuracy
- **Feature Engineering** - 15+ features including claim patterns, temporal analysis, and behavioral indicators

### 📄 Document Analysis
- **OCR Processing** - Extract text from uploaded documents using Tesseract
- **Image Hash Comparison** - Detect duplicate or manipulated images
- **Fraud Flag Detection** - Identify suspicious patterns in document content

## 🏗️ Project Structure

```
Insurance_Fraud_Detection/
├── Insurance_fraud/              # Main Django project
│   ├── accounts/                 # User authentication & roles
│   ├── claims/                   # Claim submission & management
│   ├── fraud_detection/          # Fraud scoring & rules
│   ├── investigations/           # Investigation workflows
│   ├── analytics/                # Analytics & reporting
│   ├── ml_models/                # ML training & saved models
│   │   ├── data/                 # Training datasets
│   │   ├── saved_models/         # Trained model files
│   │   ├── train_models.py       # Model training pipeline
│   │   └── dataset_generator.py  # Synthetic data generation
│   ├── templates/                # HTML templates
│   ├── static/                   # CSS, JS, images
│   └── media/                    # Uploaded files
└── requirements.txt              # Python dependencies
```

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) (for document analysis)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Insurance_Fraud_Detection
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # source .venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   cd Insurance_fraud
   python manage.py migrate
   ```

5. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Main site: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

### Training ML Models

To train/retrain the fraud detection models:

```bash
cd Insurance_fraud
python ml_models/train_models.py
```

This will:
- Load the training dataset
- Train Logistic Regression, Random Forest, and XGBoost models
- Evaluate and compare model performance
- Save trained models to `ml_models/saved_models/`

## 🔐 User Roles

| Role | Permissions |
|------|-------------|
| **Customer** | Submit claims, view own claims status |
| **Administrator** | Full access, manage users, assign investigators, view analytics |

## 📊 Fraud Scoring

Claims are evaluated through a multi-stage pipeline:

| Stage | Score Range | Description |
|-------|-------------|-------------|
| Rule-Based | 0-100 | Pattern matching and business rules |
| ML Probability | 0-1 | Machine learning prediction confidence |
| Image Analysis | 0-100 | Image manipulation and duplicate detection |
| Document Verification | 0-100 | OCR and document authenticity checks |

**Risk Levels:**
- 🟢 **Low Risk**: Final score < 40
- 🟡 **Medium Risk**: Final score 40-70
- 🔴 **High Risk**: Final score ≥ 70

## 🛠️ Technologies

| Category | Technologies |
|----------|--------------|
| **Backend** | Django 6.0 |
| **Database** | SQLite (dev), PostgreSQL (prod) |
| **ML/AI** | scikit-learn, XGBoost |
| **Image Processing** | OpenCV, Pillow, imagehash |
| **OCR** | Tesseract (pytesseract) |
| **Data** | pandas, NumPy |
| **Visualization** | matplotlib, seaborn |

## 📁 Key Models

### Claim
- Unique claim ID, customer info, policy details
- Claim type, amount, incident information
- Status tracking and agent assignment

### FraudScore
- Individual stage scores (rule-based, ML, image, document)
- Final weighted risk score
- Explainability data (fraud reasons, feature importance)

### Investigation
- Case management with priority levels
- Investigator assignment and notes
- Resolution tracking and audit trail

## 🧪 Testing

```bash
cd Insurance_fraud
python manage.py test
```

## 📝 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
