# 🚀 Employee Task Recommendation System

Hệ thống AI-powered phân công công việc cho nhân viên dựa trên Machine Learning và Gemini AI.
---

![alt text](image.png) ![alt text](image-1.png)![alt text](image-2.png)![alt text](image-3.png)![alt text](image-4.png)![alt text](image-5.png)
## 📋 Mô tả Dự án

Hệ thống sử dụng Machine Learning để phân tích và đề xuất nhân viên phù hợp nhất cho từng task dựa trên:
- Kỹ năng chuyên môn (Skills)
- Kinh nghiệm làm việc (Experience)
- Lịch sử hoàn thành task (Historical Performance)
- Workload hiện tại (Current Availability)
- AI Explanations từ Gemini API

## 🏗️ Cấu trúc Dự án

```
CDIO4_V2/
├── data/
│   ├── cleaned/                    # Dữ liệu đã được làm sạch
│   │   ├── employee_info_cleaned.csv
│   │   ├── employee_skills_cleaned.csv
│   │   ├── task_info_cleaned.csv
│   │   ├── task_assignments_cleaned.csv
│   │   └── task_requirements_cleaned.csv
│   └── models/
│       ├── recommender.joblib      # Trained ML model
│       ├── recommender_features.pkl
│       └── artifacts/
│           ├── tfidf_vectorizer.pkl
│           └── encodings.pkl
├── src/
│   ├── data_loader.py
│   ├── data_preprocessor.py
│   ├── feature_engineer.py
│   └── model_trainer.py
├── frontend/
│   ├── App.jsx                     # React Frontend
│   └── App.css
├── api.py                          # Flask Backend API
├── explanation_generator.py        # ML Recommender + AI Explanations
├── requirements.txt
└── README.md
```

## 🚀 CÀI ĐẶT & KHỞI CHẠY

### Yêu cầu hệ thống
- Python 3.8+
- Node.js 14+
- npm hoặc yarn
- 2GB RAM khả dụng
- API key của Google Gemini (cho AI explanations)

### Bước 1: Clone repository

```bash
git clone https://github.com/KimDung1/CDIO4.git
```

### Bước 2: Cấu hình 

```bash
# Tạo virtual environment
python -m venv venv

# Kích hoạt virtual environment
# Windows:
venv\Scripts\activate
# Cài đặt dependencies
pip install -r requirements.txt
```

**requirements.txt:**
```
flask==2.3.0
flask-cors==4.0.0
pandas==2.0.0
numpy==1.24.0
scikit-learn==1.3.0
xgboost==1.7.0
joblib==1.3.0
google-generativeai==0.3.0
python-dotenv==1.0.0
```

### Bước 3: Cấu hình Frontend

```bash
cd ../frontend

# Cài đặt dependencies
npm install

```

**package.json:**
```json
{
  "name": "employee-task-recommender-frontend",
  "version": "1.0.0",
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "lucide-react": "^0.263.1",
    "tailwindcss": "^3.3.0"
  }
}
```

### Bước 4: Khởi chạy hệ thống

**Terminal 1 - Backend:**
```bash
venv\Scripts\activate
python api.py
# Server chạy tại: http://localhost:5000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
# UI chạy tại: http://localhost:3000
```

---

## 🔄 LUỒNG DỮ LIỆU & XỬ LÝ

### 1. Luồng đề xuất nhân viên

```
User Input (Frontend)
    ↓
HTTP POST /api/recommend
    ↓
Backend API Validation
    ↓
Recommender Engine
    ├── Feature Engineering
    ├── Model Prediction
    └── AI Explanation Generation
    ↓
Ranked Employees + Explanations
    ↓
Frontend Display + Interaction
```

### 2. Quy trình xử lý chi tiết

#### **Bước 1: Nhận input task**

```json
{
  "title": "Payment System Microservice",
  "description": "Develop microservice for payment processing",
  "domain": "backend",
  "priority": "high",
  "estimated_hours": 100,
  "required_role_level": "senior",
  "complexity_score": 8,
  "deadline": "2025-12-15",
  "tags": "microservices,payment,java",
  "required_skills": [
    {
      "skill": "java",
      "required": true,
      "importance": 5,
      "min_level": "senior",
      "years_experience_required": 5
    }
  ]
}
```

#### **Bước 2: Validation & Preprocessing**
- ✅ Kiểm tra required fields
- ✅ Validate complexity_score (1-10), estimated_hours (>0)
- ✅ Tự động generate task_id
- ✅ Chuẩn hóa dữ liệu (lowercase, type conversion)

#### **Bước 3: Feature Engineering**

```python
def _prepare_temp_datasets(self, new_task, available_employees):
    # Tạo temporary datasets giống training data structure
    # Ánh xạ required_skills → task_requirements
    # Tạo task_assignments cho tất cả employees available
```

#### **Bước 4: Model Prediction**

```python
# Generate features
feature_matrix = self.feature_engineer.generate_all_features(temp_datasets)

# Ensure feature compatibility
X = feature_matrix[self.feature_names]

# Predict relevance scores
predictions = self.model.predict(X)
```

#### **Bước 5: Ranking & Selection**
- 📊 Sắp xếp employees theo predicted_relevance (giảm dần)
- 🏆 Chọn top K employees (mặc định: 5)
- 🔢 Thêm rank cho mỗi employee

#### **Bước 6: AI Explanation Generation**

```python
for employee in recommendations:
    explanation = self.explanation_generator.generate_explanation(
        new_task, 
        employee
    )
    employee['explanation'] = explanation
```

**Prompt Structure:**
```
🎯 THÔNG TIN TASK
- Tiêu đề, mô tả, domain, priority
- Kỹ năng yêu cầu, độ phức tạp

👤 THÔNG TIN NHÂN VIÊN
- Tên, department, role level
- Kinh nghiệm, rating, available hours

📤 YÊU CẦU ĐẦU RA
💪 Lý do phù hợp (3-4 bullet points)
⚠️ Điều cần lưu ý (1-2 bullet points)
💡 Khuyến nghị (1 bullet point)
```

#### **Bước 7: Kết quả & Visualization**

```json
{
  "success": true,
  "task_id": "TASK_20241215_143022",
  "recommendations": [
    {
      "rank": 1,
      "employee_id": "E001",
      "employee_name": "Nguyen Van A",
      "predicted_relevance": 0.895,
      "department": "Backend",
      "role_level": "senior",
      "experience_years": 8,
      "available_hours": 35,
      "avg_rating": 4.7,
      "explanation": "💪 Lý do phù hợp:\n• 8 năm kinh nghiệm Java..."
    }
  ]
}
```

---

## 🎯 API ENDPOINTS

### Database Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/info` | Database statistics |
| GET | `/api/employees` | All employees |
| GET | `/api/tasks` | All tasks |
| GET | `/api/employee-skills` | Employee skills |
| GET | `/api/task-requirements` | Task requirements |
| GET | `/api/task-assignments` | Task assignments |

### Filter Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/employees/filter` | Filter employees |
| POST | `/api/employee-skills/filter` | Filter skills |
| POST | `/api/tasks/filter` | Filter tasks |

**Request body example:**
```json
{
  "employee_id": "E001",
  "department": "Backend",
  "role_level": "senior"
}
```

### Recommendation Endpoint

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/recommend` | Get employee recommendations |

**Request body:**
```json
{
  "title": "Task title",
  "description": "Task description",
  "domain": "backend",
  "priority": "high",
  "estimated_hours": 100,
  "required_role_level": "senior",
  "complexity_score": 8,
  "deadline": "2025-12-15",
  "tags": "tag1,tag2",
  "required_skills": [
    {
      "skill": "java",
      "required": true,
      "importance": 5,
      "min_level": "senior",
      "years_experience_required": 5
    }
  ]
}
```

### Health Check

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | System health status |

---

## 🛠️ CÔNG NGHỆ SỬ DỤNG

### Frontend Stack
- **React 18** - UI Framework
- **Lucide React** - Icon library
- **Tailwind CSS** - Utility-first CSS
- **JavaScript ES6+** - Programming language

### Backend Stack
- **Flask** - REST API Framework
- **Pandas** - Data processing
- **Scikit-learn** - ML utilities
- **Joblib** - Model serialization

### AI/ML Stack
- **XGBoost/Random Forest** - Recommendation model
- **Google Gemini API** - AI explanations
- **TF-IDF** - Text feature engineering
- **Feature Engineering** - Custom feature generation

---


## 🔧 TÍNH NĂNG ĐẶC BIỆT

### 1. Click-Through Data Verification

Người dùng có thể click vào bất kỳ data element nào để verify thông tin:

```javascript
// User click vào employee name/ID
<span onClick={() => handleDataVerification('employee', rec.employee_id)}>
  {rec.employee_name}
</span>
```

**Supported Click Types:**
- 👤 **Employee ID** → Filter employees
- 🏢 **Department** → Filter by department
- 🛠️ **Skills** → Filter by skill_type
- 🌐 **Domain** → Filter tasks by domain

### 2. AI-Powered Explanations

- 🤖 Generative AI explanations với Google Gemini
- 📝 Structured prompt engineering
- 🔄 Fallback explanations khi API lỗi
- 🎯 Context-aware analysis

### 3. Real-time Database Explorer

- 🔍 Search employees by name/ID
- 🏷️ Filter by department
- 📊 Multiple database views
- ⚡ Live filtering

---

## 📈 MONITORING & LOGGING

### Prediction History

Tất cả recommendations được lưu trong `prediction_history/`:
- Định dạng JSON với timestamp
- Dùng cho analysis và debugging
- Automatic cleanup old predictions

**Example log file:**
```json
{
  "timestamp": "2024-12-15T14:30:22",
  "task_id": "TASK_20241215_143022",
  "recommendations": [...],
  "execution_time_ms": 1250
}
```

### Health Monitoring

- Endpoint `/api/health` cho system status
- Comprehensive error logging
- API request/response logging

---

## 🎯 LỢI ÍCH HỆ THỐNG

| Lợi ích | Mô tả |
|---------|-------|
| **Data-Driven Decisions** | Phân công dựa trên ML predictions |
| **Transparency** | AI explanations giải thích lý do đề xuất |
| **Efficiency** | Tự động hóa quy trình phân công |
| **User Experience** | Interface trực quan, tương tác real-time |
| **Scalability** | Modular architecture dễ mở rộng |
| **Verification** | Click-through data validation |

---

## 🔮 HƯỚNG PHÁT TRIỂN

- [ ] Integration với HR systems
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] Mobile responsive design
- [ ] Automated retraining pipeline
- [ ] Advanced explanation customization
- [ ] Real-time collaboration features
- [ ] Performance optimization
- [ ] A/B testing framework
- [ ] Enhanced security features

---
