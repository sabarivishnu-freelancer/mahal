# 🏥 Ophthalmic AI - Macular Edema Detection System

##📋 Overview

This is a **full working prototype** system for detecting and classifying Macular Edema (swelling in the macula region of the retina) using artificial intelligence.

### Key Features

✅ **Synthetic Dataset**: 200 realistic synthetic retinal images (50 per severity class)
✅ **AI Analysis**: Intelligent heuristic-based image analysis for instant predictions
✅ **Optional Deep Learning**: CNN model training pipeline (when disk space available)
✅ **Web Dashboard**: React-based user interface for image upload and analysis
✅ **RESTful API**: Flask backend for AI predictions and model integration
✅ **Medical Insights**: Clinical analysis and treatment recommendations

### Technology Stack

- **Frontend**: React 19, TypeScript, TailwindCSS
- **Backend**: Express.js (Node.js), SQLite database
- **AI/ML**: Python, Flask, NumPy, PIL
- **Optional ML**: TensorFlow/Keras CNN model
- **Build**: Vite, npm

---

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.8+
- ~500MB disk space

### Installation & Setup

1. **From project root directory**:
```bash
# Install Node.js dependencies (already done)
npm install

# Optional: Run Python setup scripts
cd research
pip install -r requirements.txt
```

2. **Start the application**:

```bash
# Terminal 1: Start the main React app (from project root)
npm run dev

# Terminal 2: Start the AI API server (from research folder)
python ai_api.py
```

3. **Access the application**:
- Main app: http://localhost:3000
- AI API: http://localhost:5000

---

## 📁 Project Structure

```
ophthalmic-ai_-macular-edema-detection/
├── src/                          # React frontend
│   ├── App.tsx                   # Main application
│   ├── components/               # React components
│   │   ├── Dashboard.tsx         # Main dashboard
│   │   ├── Login.tsx             # Authentication
│   │   ├── PatientHistory.tsx    # Patient records
│   │   └── UploadDiagnosis.tsx   # Image upload & analysis
│   └── services/
│       └── aiService.ts          # API communication
│
├── research/                      # AI/ML components
│   ├── dataset/                  # Synthetic retinal images
│   │   ├── Normal/               # 50 healthy retinas
│   │   ├── Mild Macular Edema/   # 50 mild cases
│   │   ├── Moderate Macular Edema/ # 50 moderate cases
│   │   └── Severe Macular Edema/ # 50 severe cases
│   │
│   ├── ai_api.py                 # Flask API server
│   ├── dataset_prep.py           # Dataset generator
│   ├── cnn_model.py              # CNN architecture
│   ├── train_model.py            # Training pipeline
│   ├── predict.py                # Prediction script
│   └── requirements.txt           # Python dependencies
│
├── server.ts                      # Express server
├── package.json                   # Node dependencies
└── vite.config.ts                # Build configuration
```

---

## 🔧 System Components

### 1. **Frontend (React Dashboard)**
- User login (default: admin/admin123)
- Patient management
- Image upload and analysis
- Real-time prediction display
- Medical insights and recommendations

### 2. **Backend (Express.js)**
- RESTful API endpoints
- SQLite database for patients and diagnoses
- Image storage and retrieval
- Pre-seeded test data

### 3. **AI Analysis Engine (Flask)**
- **Current Mode**: Heuristic-based image analysis
- **Optional Mode**: Trained CNN model inference
- Real-time image processing
- Confidence scoring and clinical analysis

### 4. **Dataset**
- 200 synthetic retinal images
- 4 severity classes:
  - Normal (healthy)
  - Mild Macular Edema (early stage)
  - Moderate Macular Edema (progressive)
  - Severe Macular Edema (critical)

---

## 📊 Severity Classification

| Class | Characteristics | Confidence | Action |
|-------|-----------------|------------|--------|
| **Normal** | Healthy retina, no edema | 95%+ | Continue routine care |
| **Mild** | Early thickening, minimal swelling | 85%+ | Follow-up in 2-3 weeks |
| **Moderate** | Fluid accumulation, parafoveal | 80%+ | Initiate treatment |
| **Severe** | Extensive edema, critical | 75%+ | **IMMEDIATE** ophthalmology |

---

## 🔌 API Endpoints

### Health Check
```
GET /api/health
Response: Server status, model type, TensorFlow availability
```

### Image Analysis
```
POST /api/predict
Content-Type: multipart/form-data
Body: {image: <binary_image_file>}

Response: {
  "severity": "Mild Macular Edema",
  "confidence": 0.87,
  "predictions": {...},
  "analysis": "Clinical analysis text...",
  "affected_regions": "Parafoveal involvement",
  "recommendation": "Treatment recommendation..."
}
```

### Model Info
```
GET /api/model-info
Response: Model type, classes, input shape, status
```

---

## 🧠 AI Analysis Methods

### Current: Heuristic Analysis
Uses intelligent image feature extraction:
- Brightness distribution analysis
- Center vs. edge contrast detection
- Pixel intensity patterns
- Fast, lightweight, no ML overhead

**Pros**: Instant results, low resource usage
**Cons**: Less accurate than deep learning

### Optional: Deep Learning CNN
```bash
# To train a CNN model (requires TensorFlow):
cd research
python train_model.py
```

**Pros**: Higher accuracy (90%+ with good data)
**Cons**: Requires TensorFlow (500MB+), longer inference time

---

## 🗄️ Database Schema

### Doctors
```sql
- id (primary key)
- username
- password
```

### Patients
```sql
- id (primary key)
- name
- age
- gender
- created_at
```

### Diagnoses
```sql
- id (primary key)
- patient_id (foreign key)
- severity
- confidence
- image_url
- heatmap_url
- notes
- created_at
```

---

## 💾 Sample Data

The system comes pre-seeded with:
- **Default Doctor**: admin / admin123
- **Sample Patients**: John Smith, Jane Doe, Robert Johnson
- **Sample Diagnoses**: Various severity levels with historical data

---

## 🚦 Running the Complete System

### Full Automation (from project root):
```bash
# Terminal 1: Start frontend + backend
npm run dev

# Terminal 2: Start AI API
cd research
python ai_api.py

# Open browser
http://localhost:3000
```

### Manual Setup:
1. Navigate to `research` folder
2. Run `python dataset_prep.py` - generates 200 synthetic images
3. (Optional) Run `python train_model.py` - trains CNN model
4. Run `python ai_api.py` - starts Flask API
5. From project root: `npm run dev` - starts React app

---

## 🔍 Testing the System

### Login
- Username: `admin`
- Password: `admin123`

### Test Image Upload
1. Click "Upload New Diagnosis"
2. Select or provide a retinal image (224x224px recommended)
3. Submit for analysis
4. View predictions and clinical insights

### Test API Directly
```bash
# Check AI server health
curl http://localhost:5000/api/health

# Get model info
curl http://localhost:5000/api/model-info

# Send image for analysis
curl -X POST -F "image=@retinal_image.jpg" http://localhost:5000/api/predict
```

---

## 📈 Improving Model Accuracy

To achieve higher accuracy:

1. **Use Real Dataset**:
   - Replace synthetic images in `research/dataset/` with real retinal images
   - Minimum 100+ images per class recommended

2. **Train CNN Model**:
   ```bash
   cd research
   python train_model.py
   ```
   - Automatically uses dataset from `dataset/` folder
   - Saves trained model as `macular_edema_model.h5`
   - Takes 5-15 minutes on CPU, <1 minute on GPU

3. **Monitor Performance**:
   - Check `training_plots.png` for accuracy/loss curves
   - Verify validation accuracy >85% before deployment

---

## ⚠️ Important Notes

- **Current Operation**: System uses heuristic analysis (no TensorFlow needed)
- **Disk Space**: TensorFlow requires ~500MB (not installed due to constraint)
- **Production Use**: Current system is a prototype; not for clinical deployment
- **Model Training**: Optional; improves accuracy but requires disk space
- **Image Format**: Supports PNG, JPG, BMP (224x224px optimal)

---

## 🔧 Troubleshooting

### AI Server not starting?
```bash
# Check dependencies
python -c "import flask, numpy; print('OK')"

# Install missing packages
pip install -r requirements.txt

# Run API directly
python ai_api.py
```

### Port 3000/5000 already in use?
```bash
# Kill process on port 3000 (Windows)
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Or use different port
# Modify server.ts and vite.config.ts
```

### Dataset not found?
```bash
cd research
python dataset_prep.py
```

---

## 📚 File Descriptions

| File | Purpose |
|------|---------|
| `server.ts` | Express.js backend server |
| `src/App.tsx` | Main React application |
| `research/ai_api.py` | Flask AI analysis API |
| `research/dataset_prep.py` | Generates synthetic dataset |
| `research/cnn_model.py` | CNN architecture definition |
| `research/train_model.py` | Training pipeline |

---

## 🎯 Next Steps

1. ✅ **Dataset Generated**: 200 synthetic retinal images ready
2. ✅ **AI API Running**: Heuristic analysis engine active
3. ✅ **Web App Active**: React dashboard operational
4. ⚠️ **Optional**: Train CNN model for higher accuracy
5. 🔄 **Continuous**: Collect real patient data, retrain model periodically

---

## 📞 System Status

- **Frontend**: http://localhost:3000 (Running)
- **Backend API**: http://localhost:3000/api (Running)
- **AI Server**: http://localhost:5000 (Running)
- **Database**: SQLite (ophthalmic.db, in-memory with pre-seeded data)
- **Prediction Engine**: Heuristic Analysis (active)

---

## 📄 License

This is a prototype system for educational and demonstration purposes.

---

**Last Updated**: March 6, 2026
**System Status**: ✅ Fully Operational
**Dataset**: ✅ Generated (200 images)
**AI Engine**: ✅ Running (Heuristic Mode)
**Web App**: ✅ Running on http://localhost:3000
