"""
recommender.py
Purpose: Production inference - recommend top K employees for new tasks from web form
Integrated with ExplanationGenerator for AI explanations
"""

import pandas as pd
import numpy as np
import pickle
import joblib
import json
import sys
import os
import logging
import google.generativeai as genai
import warnings
from datetime import datetime

warnings.filterwarnings("ignore", category=FutureWarning)

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# API Key configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyBU3jUrB-JIZjPX2m2H7lY6m4I5ZTM-H54")

if not GEMINI_API_KEY:
    logger.error("⚠ GEMINI_API_KEY không được cấu hình.")
else:
    genai.configure(api_key=GEMINI_API_KEY)
    logger.info("✓ Gemini API key đã được cấu hình.")


class ExplanationGenerator:
    def __init__(self):
        self.ready = bool(GEMINI_API_KEY)
        self.model_name = self._get_available_model()
        
    def _get_available_model(self):
        """Tự động chọn model có sẵn - ĐÃ SỬA LỖI"""
        try:
            # Kiểm tra model có sẵn
            available_models = genai.list_models()
            available_model_names = [model.name for model in available_models]
        
            logger.info(f"📋 Total available Gemini models: {len(available_model_names)}")
        
            # In ra 10 model đầu tiên để debug
            logger.info("🔍 First 10 available models:")
            for i, model_name in enumerate(available_model_names[:10]):
                logger.info(f"  {i+1}. {model_name}")
        
            # Danh sách model ưu tiên với các pattern khác nhau
            preferred_model_patterns = [
                "gemini-1.5-flash",  # Pattern mới nhất
                "gemini-1.5-pro",    # Pattern pro
                "gemini-1.0-pro",    # Pattern cũ hơn
                "gemini-pro",        # Pattern cơ bản
            ]
        
            # Tìm model phù hợp theo pattern
            for pattern in preferred_model_patterns:
                for model_name in available_model_names:
                    if pattern in model_name:
                        logger.info(f"✅ Found matching model: {model_name} (pattern: {pattern})")
                        return model_name
        
            # Fallback: dùng model đầu tiên hỗ trợ generateContent
            logger.info("🔄 Trying fallback: first model with generateContent support")
            for model in available_models:
                if hasattr(model, 'supported_generation_methods') and 'generateContent' in model.supported_generation_methods:
                    logger.info(f"🔄 Fallback to model: {model.name}")
                    return model.name
        
            # Last resort: thử các model phổ biến cứng
            fallback_models = [
                "models/gemini-pro",
                "models/gemini-1.0-pro",
                "models/gemini-1.0-pro-001"
            ]
        
            for model_name in fallback_models:
                if model_name in available_model_names:
                    logger.info(f"🚨 Using hardcoded fallback: {model_name}")
                    return model_name
        
            logger.error("❌ No suitable Gemini models found!")
            # In tất cả models để debug
            logger.error("🔍 All available models:")
            for model_name in available_model_names:
                logger.error(f"   - {model_name}")
            return None
        
        except Exception as e:
            logger.error(f"❌ Error getting available models: {e}")
            return "models/gemini-pro"  # Fallback mặc định
    def _build_prompt(self, task, employee):
        # Xử lý required_skills an toàn
        required_skills_list = task.get("required_skills", [])
        if isinstance(required_skills_list, list) and required_skills_list:
            if isinstance(required_skills_list[0], dict):
                required_skills = ", ".join([s.get("skill", "") for s in required_skills_list])
            else:
                required_skills = ", ".join(required_skills_list)
        else:
            required_skills = "Không có kỹ năng cụ thể"
        
        tags = task.get("tags", "").replace(",", ", ")

        prompt = f"""
Bạn là một hệ thống AI chuyên phân tích và đề xuất phân công nhân sự cho dự án phần mềm.
Mục tiêu: Giải thích một cách **logic, có bằng chứng**, vì sao nhân viên dưới đây phù hợp cho task được giao.

========================
## 🎯 THÔNG TIN CHI TIẾT VỀ TASK
- **Task ID:** {task.get('task_id', 'Unknown')}
- **Tiêu đề:** {task.get('title', 'Unknown')}
- **Mô tả:** {task.get('description', 'Unknown')}
- **Domain:** {task.get('domain', 'Unknown')}
- **Mức độ ưu tiên:** {task.get('priority', 'Unknown')}
- **Thời gian ước tính:** {task.get('estimated_hours', 'Unknown')} giờ
- **Độ phức tạp:** {task.get('complexity_score', 'Unknown')}/10
- **Deadline:** {task.get('deadline', 'Unknown')}
- **Tags:** {tags}

### 🛠 Các kỹ năng yêu cầu:
{required_skills}

Hãy phân tích xem task này thực tế đòi hỏi những kỹ năng gì, mức độ khó ra sao, và vì sao nhân viên bên dưới đáp ứng được.

========================
## 👤 THÔNG TIN NHÂN VIÊN
- **Tên:** {employee.get('employee_name', 'Unknown')}
- **ID:** {employee.get('employee_id', 'Unknown')}
- **Bộ phận:** {employee.get('department', 'Unknown')}
- **Cấp độ (Role Level):** {employee.get('role_level', 'Unknown')}
- **Kinh nghiệm:** {employee.get('experience_years', 'Unknown')} năm
- **Giờ khả dụng mỗi tuần:** {employee.get('available_hours', 'Unknown')} giờ
- **Rating trung bình:** {employee.get('avg_rating', 'Unknown')}/5
- **Điểm phù hợp dự đoán:** {employee.get('predicted_relevance', 'Unknown')}

### 📌 Gợi ý phân tích AI:
- So khớp **kỹ năng yêu cầu** với **kỹ năng + kinh nghiệm thực tế**.
- Đánh giá mức độ phù hợp dựa vào role level, số năm kinh nghiệm và rating.
- Giải thích tại sao điểm relevance cao giúp phù hợp task này.
- Nếu task thuộc Backend, Microservices, Java, Spring Boot → phân tích chuyên sâu thêm.
- Chỉ ra những yếu tố nhân sự nổi bật giúp hoàn thành task đúng deadline.

========================
## 📤 YÊU CẦU ĐẦU RA
### {task.get('title', 'Task')}
### 💪 Lý do nhân viên phù hợp (3-4 bullet)
- Liên hệ trực tiếp kỹ năng yêu cầu ↔ kỹ năng nhân viên
- Nhấn mạnh kinh nghiệm, level, performance, độ tin cậy
- Đề cập sự phù hợp với domain
- Giải thích tính logic của điểm predicted relevance

### ⚠️ Điều cần lưu ý (1–2 bullet)
- Workload, kiến thức cần cập nhật thêm, deadline

### 💡 Khuyến nghị (1 bullet)
- Gợi ý cách giao task, hỗ trợ, code review, hoặc pairing

**VIẾT BẰNG TIẾNG VIỆT** - Ngắn gọn, chuyên nghiệp, rõ ràng.
**ĐỘ DÀI:** Tối đa 250 từ.
"""
        return prompt

    def generate_explanation(self, task_info, employee_info):
        if not self.ready:
            return "Không thể tạo lời giải thích do thiếu API key Gemini."

        if not self.model_name:
            return "Không thể tạo lời giải thích do không tìm thấy model phù hợp."

        try:
            prompt = self._build_prompt(task_info, employee_info)
            model = genai.GenerativeModel(model_name=self.model_name)
            response = model.generate_content(prompt)
            logger.info(f"✓ Tạo lời giải thích thành công cho {employee_info.get('employee_name', 'Unknown')}")
            return response.text.strip()

        except Exception as e:
            logger.error(f"Lỗi gọi Gemini API: {e}")
            # Fallback explanation khi API lỗi
            return self._generate_fallback_explanation(task_info, employee_info)

    def _generate_fallback_explanation(self, task_info, employee_info):
        """Tạo explanation mặc định khi API lỗi"""
        employee_name = employee_info.get('employee_name', 'Nhân viên')
        relevance_score = employee_info.get('predicted_relevance', 0)
        experience = employee_info.get('experience_years', 0)
        department = employee_info.get('department', '')
        role_level = employee_info.get('role_level', '')
        
        explanation = f"""
💪 ĐIỂM MẠNH PHÙ HỢP:
• {employee_name} có {experience} năm kinh nghiệm phù hợp với yêu cầu task
• Role level {role_level} đáp ứng yêu cầu công việc
• Điểm phù hợp {relevance_score:.3f} cho thấy khả năng hoàn thành task cao
• Phòng ban {department} phù hợp với domain {task_info.get('domain', '')}

⚠️ LƯU Ý:
• Cần kiểm tra workload hiện tại của nhân viên

💡 ĐỀ XUẤT:
• Phân công task kèm theo hỗ trợ ban đầu
"""
        return explanation.strip()


class Recommender:
    """
    Production inference engine for employee recommendations
    Integrated with ExplanationGenerator for AI explanations
    """
    
    def __init__(self, model_path: str = 'models/recommender.joblib',
                 data_path: str = 'data/cleaned'):
        """Initialize recommender with trained model and reference data"""
        
        try:
            # Load model and features
            self.model = joblib.load(model_path)
            feature_path = model_path.replace('.joblib', '_features.pkl')
            self.feature_names = joblib.load(feature_path)
            
            # Initialize feature engineer
            sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
            from feature_engineer import FeatureEngineer
            self.feature_engineer = FeatureEngineer()
            
            # Load the TRAINED TF-IDF vectorizer
            artifacts_path = 'models/artifacts'
            with open(f'{artifacts_path}/tfidf_vectorizer.pkl', 'rb') as f:
                self.feature_engineer.tfidf_vectorizer = pickle.load(f)
            
            # Load reference data
            self.employee_info = pd.read_csv(f'{data_path}/employee_info_cleaned.csv')
            self.employee_skills = pd.read_csv(f'{data_path}/employee_skills_cleaned.csv')
            self.task_info = pd.read_csv(f'{data_path}/task_info_cleaned.csv')
            self.task_assignments = pd.read_csv(f'{data_path}/task_assignments_cleaned.csv')
            self.task_requirements = pd.read_csv(f'{data_path}/task_requirements_cleaned.csv')
            
            self._data_loaded = True
            print(f"✓ Recommender initialized")
            print(f"  Model: {model_path}")
            print(f"  Features: {len(self.feature_names)}")
            print(f"  Employees: {len(self.employee_info)}")
            
        except Exception as e:
            logger.error(f"❌ Lỗi khởi tạo Recommender: {e}")
            self._data_loaded = False
            return
        
        # Initialize ExplanationGenerator
        self.explanation_generator = ExplanationGenerator()
        print(f"  Explanation Generator: {'Ready' if self.explanation_generator.ready else 'Not ready'}")
        if self.explanation_generator.model_name:
            print(f"  Gemini Model: {self.explanation_generator.model_name}")
        
        # Create directories for saving results
        os.makedirs('temp', exist_ok=True)
        os.makedirs('prediction_history', exist_ok=True)
    
    def recommend_with_explanations(self, new_task: dict, top_k: int = 5) -> dict:
        """
        Recommend top K employees for a new task with AI explanations
        """
        if not self._data_loaded:
            return {
                "success": False,
                "error": "Recommender chưa được khởi tạo đúng cách"
            }
        
        # Generate task_id if not provided
        if 'task_id' not in new_task:
            new_task['task_id'] = f"TASK_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Validate input
        try:
            self._validate_task(new_task)
        except ValueError as e:
            return {
                "success": False,
                "error": str(e)
            }
        
        # Get available employees
        available_employees = self.employee_info[
            self.employee_info['available_hours'] > 0
        ].copy()
        
        if len(available_employees) == 0:
            return {
                "success": False,
                "error": "Không tìm thấy nhân viên khả dụng"
            }
        
        try:
            # Convert new_task to temporary datasets
            temp_datasets = self._prepare_temp_datasets(new_task, available_employees)
            
            # Generate features using FeatureEngineer
            feature_matrix = self.feature_engineer.generate_all_features(temp_datasets)
            
            # Extract features (drop task_id, employee_id, relevance_score)
            X = feature_matrix[[col for col in feature_matrix.columns 
                               if col in self.feature_names]]
            
            # Ensure all features exist - SỬA LỖI SettingWithCopyWarning
            missing_features = [feature for feature in self.feature_names if feature not in X.columns]
            if missing_features:
                X = X.copy()  # Tạo bản copy để tránh warning
                for feature in missing_features:
                    X.loc[:, feature] = 0
            
            # Reorder to match training
            X = X[self.feature_names]
            
            # Predict
            predictions = self.model.predict(X)
            
            # Combine predictions with employee info
            results = []
            for i, (_, employee) in enumerate(available_employees.iterrows()):
                results.append({
                    'employee_id': employee['employee_id'],
                    'employee_name': employee['name'],
                    'predicted_relevance': float(predictions[i]),
                    'department': employee['department'],
                    'role_level': employee['role_level'],
                    'experience_years': int(employee['experience_years']),
                    'available_hours': int(employee['available_hours']),
                    'avg_rating': float(employee['avg_rating'])
                })
            
            # Sort and rank
            results.sort(key=lambda x: x['predicted_relevance'], reverse=True)
            
            # Add rank and get top K
            recommendations = []
            for rank, result in enumerate(results[:top_k], 1):
                recommendations.append({'rank': rank, **result})
            
            # Generate explanations for each recommended employee
            print("🧠 Generating AI explanations...")
            for i, employee in enumerate(recommendations):
                print(f"  📝 Generating explanation for {employee['employee_name']} ({i+1}/{len(recommendations)})")
                explanation = self.explanation_generator.generate_explanation(new_task, employee)
                employee['explanation'] = explanation
            
            # Prepare final result
            final_result = {
                "success": True,
                "task_id": new_task['task_id'],
                "task_title": new_task['title'],
                "timestamp": datetime.now().isoformat(),
                "recommendations": recommendations,
                "total_recommendations": len(recommendations)
            }
            
            # Save to prediction history
            self._save_prediction_history(final_result)
            
            return final_result
            
        except Exception as e:
            logger.error(f"❌ Lỗi trong quá trình đề xuất: {e}")
            return {
                "success": False,
                "error": f"Lỗi hệ thống: {str(e)}"
            }
    
    def _validate_task(self, task: dict):
        """Validate required task fields from web form"""
        required = [
            'title', 'description', 'domain', 'priority',
            'estimated_hours', 'required_role_level', 'complexity_score',
            'deadline', 'tags', 'required_skills'
        ]
        
        for field in required:
            if field not in task:
                raise ValueError(f"Thiếu trường bắt buộc: {field}")
        
        if not (1 <= task['complexity_score'] <= 10):
            raise ValueError("complexity_score phải từ 1-10")
        
        if task['estimated_hours'] <= 0:
            raise ValueError("estimated_hours phải lớn hơn 0")
    
    def _prepare_temp_datasets(self, new_task: dict, available_employees: pd.DataFrame) -> dict:
        """
        Prepare temporary datasets that mimic training data structure
        Fixed type conversion for web form data
        """
        
        # Create task_info with single new task - FIXED TYPE CONVERSION
        task_info_temp = pd.DataFrame([{
            'task_id': new_task['task_id'],
            'title': str(new_task['title']).lower(),
            'description': str(new_task['description']).lower(),
            'domain': str(new_task['domain']).lower(),
            'priority': str(new_task['priority']).lower(),
            'estimated_hours': float(new_task['estimated_hours']),
            'required_role_level': str(new_task['required_role_level']).lower(),  # FIXED
            'complexity_score': int(new_task['complexity_score']),
            'deadline': new_task['deadline'],
            'tags': str(new_task['tags']).lower()
        }])
        
        # Create task_requirements from required_skills - FIXED TYPE CONVERSION
        task_requirements_temp = []
        for skill in new_task['required_skills']:
            task_requirements_temp.append({
                'task_id': new_task['task_id'],
                'skill': str(skill['skill']).lower(),
                'required': skill['required'],
                'importance': skill['importance'],
                'min_level': str(skill['min_level']).lower(),  # FIXED
                'years_experience_required': skill['years_experience_required']
            })
        task_requirements_temp = pd.DataFrame(task_requirements_temp)
        
        # Create task_assignments for all available employees
        task_assignments_temp = []
        for _, employee in available_employees.iterrows():
            task_assignments_temp.append({
                'task_id': new_task['task_id'],
                'employee_id': employee['employee_id'],
                'relevance_score': 3,  # Dummy value (not used in prediction)
                'quality_rating': 3.5,  # Dummy value
                'actual_hours': new_task['estimated_hours']  # Dummy value
            })
        task_assignments_temp = pd.DataFrame(task_assignments_temp)
        
        # Return datasets in expected format
        return {
            'task_info': task_info_temp,
            'task_assignments': task_assignments_temp,
            'task_requirements': task_requirements_temp,
            'employee_info': available_employees,
            'employee_skills': self.employee_skills
        }
    
    def _save_prediction_history(self, result: dict):
        """Save prediction results to history file"""
        try:
            history_file = f"prediction_history/prediction_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"✓ Prediction saved to: {history_file}")
        except Exception as e:
            print(f"⚠ Error saving prediction history: {e}")


def main():
    """Command line interface for testing"""
    
    if len(sys.argv) < 2:
        print("Usage: python recommender.py <task_json_file> [top_k]")
        print("Example: python recommender.py test_tasks/new_task.json 5")
        sys.exit(1)
    
    task_file = sys.argv[1]
    top_k = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    
    # Load task
    if not os.path.exists(task_file):
        print(f"Error: File not found: {task_file}")
        sys.exit(1)
    
    with open(task_file, 'r', encoding='utf-8') as f:
        new_task = json.load(f)
    
    print("\n" + "="*80)
    print("EMPLOYEE RECOMMENDATION WITH AI EXPLANATIONS")
    print("="*80)
    print(f"\nTask: {new_task['title']}")
    print(f"Domain: {new_task['domain']}")
    print(f"Priority: {new_task['priority']}")
    print(f"Complexity: {new_task['complexity_score']}/10")
    print(f"Estimated Hours: {new_task['estimated_hours']}")
    
    # Initialize and recommend
    print("\nInitializing recommender...")
    recommender = Recommender()
    
    if not recommender._data_loaded:
        print("❌ Failed to initialize recommender")
        sys.exit(1)
    
    print(f"\nGenerating top {top_k} recommendations with explanations...")
    result = recommender.recommend_with_explanations(new_task, top_k=top_k)
    
    # Display results
    if result['success']:
        print("\n" + "="*80)
        print(f"TOP {result['total_recommendations']} RECOMMENDED EMPLOYEES WITH EXPLANATIONS")
        print("="*80)
        
        for rec in result['recommendations']:
            print(f"\n[Rank {rec['rank']}] {rec['employee_name']} ({rec['employee_id']})")
            print(f"  Predicted Relevance: {rec['predicted_relevance']:.3f}")
            print(f"  Department: {rec['department']}")
            print(f"  Role Level: {rec['role_level']}")
            print(f"  Experience: {rec['experience_years']} years")
            print(f"  Available Hours: {rec['available_hours']}")
            print(f"  Avg Rating: {rec['avg_rating']:.1f}/5.0")
            print(f"  Explanation: {rec['explanation'][:200]}...")
    else:
        print(f"\nError: {result.get('error', 'Unknown error')}")
    
    print(f"\n✓ Results saved to prediction history")
    print("\n" + "="*80)


if __name__ == "__main__":
    main()