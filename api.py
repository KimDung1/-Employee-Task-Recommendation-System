"""
Flask REST API for Employee Task Recommendation System
Endpoints:
    - GET /api/info - Database information
    - GET /api/employees - List all employees
    - GET /api/tasks - List all tasks
    - GET /api/employee-skills - List all employee skills
    - GET /api/task-requirements - List all task requirements
    - GET /api/task-assignments - List all task assignments
    - POST /api/employees/filter - Filter employees
    - POST /api/employee-skills/filter - Filter employee skills
    - POST /api/tasks/filter - Filter tasks
    - POST /api/task-requirements/filter - Filter task requirements
    - POST /api/task-assignments/filter - Filter task assignments
    - POST /api/recommend - Get recommendations for new task
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import sys
import os
import logging
from datetime import datetime

# Import recommender
from explanation_generator import Recommender

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Initialize recommender
try:
    recommender = Recommender()
    logger.info("✓ Recommender initialized successfully")
except Exception as e:
    logger.error(f"✗ Failed to initialize recommender: {e}")
    recommender = None


# ==================== HELPER FUNCTIONS ====================

def load_database_info():
    """Load database statistics"""
    try:
        data_path = 'data/cleaned'
        employee_info = pd.read_csv(f'{data_path}/employee_info_cleaned.csv')
        employee_skills = pd.read_csv(f'{data_path}/employee_skills_cleaned.csv')
        task_info = pd.read_csv(f'{data_path}/task_info_cleaned.csv')
        task_assignments = pd.read_csv(f'{data_path}/task_assignments_cleaned.csv')
        task_requirements = pd.read_csv(f'{data_path}/task_requirements_cleaned.csv')
        
        return {
            'success': True,
            'total_employees': len(employee_info),
            'total_tasks': len(task_info),
            'total_skills': len(employee_skills),
            'total_assignments': len(task_assignments),
            'total_requirements': len(task_requirements),
            'timestamp': datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error loading database info: {e}")
        return {'success': False, 'error': str(e)}


def load_employees():
    """Load employee list"""
    try:
        data_path = 'data/cleaned'
        employees = pd.read_csv(f'{data_path}/employee_info_cleaned.csv')
        
        # Convert to dict and handle NaN
        employees_list = employees.fillna('').to_dict('records')
        
        return {
            'success': True,
            'employees': employees_list,
            'count': len(employees_list)
        }
    except Exception as e:
        logger.error(f"Error loading employees: {e}")
        return {'success': False, 'error': str(e), 'employees': []}


def load_tasks():
    """Load task list"""
    try:
        data_path = 'data/cleaned'
        tasks = pd.read_csv(f'{data_path}/task_info_cleaned.csv')
        
        # Convert to dict and handle NaN
        tasks_list = tasks.fillna('').to_dict('records')
        
        return {
            'success': True,
            'tasks': tasks_list,
            'count': len(tasks_list)
        }
    except Exception as e:
        logger.error(f"Error loading tasks: {e}")
        return {'success': False, 'error': str(e), 'tasks': []}


def load_employee_skills():
    """Load employee skills"""
    try:
        data_path = 'data/cleaned'
        skills = pd.read_csv(f'{data_path}/employee_skills_cleaned.csv')
        
        # Ánh xạ tên cột để chuẩn hóa
        column_mapping = {
            'employee_id': 'employee_id',
            'skill': 'skill_name',
            'skill_name': 'skill_name',
            'level': 'proficiency_level',
            'proficiency_level': 'proficiency_level',
            'years': 'years_experience',
            'years_experience': 'years_experience',
            'type': 'skill_type',
            'skill_type': 'skill_type'
        }
        # Đổi tên các cột có trong DataFrame
        skills = skills.rename(columns={k: v for k, v in column_mapping.items() if k in skills.columns})
        
        # Convert to dict and handle NaN
        skills_list = skills.fillna('').to_dict('records')
        
        return {
            'success': True,
            'employee_skills': skills_list,
            'count': len(skills_list)
        }
    except Exception as e:
        logger.error(f"Error loading employee skills: {e}")
        return {'success': False, 'error': str(e), 'employee_skills': []}


def load_task_requirements():
    """Load task requirements"""
    try:
        data_path = 'data/cleaned'
        requirements = pd.read_csv(f'{data_path}/task_requirements_cleaned.csv')
        
        # Convert to dict and handle NaN
        requirements_list = requirements.fillna('').to_dict('records')
        
        return {
            'success': True,
            'task_requirements': requirements_list,
            'count': len(requirements_list)
        }
    except Exception as e:
        logger.error(f"Error loading task requirements: {e}")
        return {'success': False, 'error': str(e), 'task_requirements': []}


def load_task_assignments():
    """Load task assignments"""
    try:
        data_path = 'data/cleaned'
        assignments = pd.read_csv(f'{data_path}/task_assignments_cleaned.csv')
        
        # Convert to dict and handle NaN
        assignments_list = assignments.fillna('').to_dict('records')
        
        return {
            'success': True,
            'task_assignments': assignments_list,
            'count': len(assignments_list)
        }
    except Exception as e:
        logger.error(f"Error loading task assignments: {e}")
        return {'success': False, 'error': str(e), 'task_assignments': []}


# ==================== FILTER ENDPOINTS ====================

@app.route('/api/employees/filter', methods=['POST'])
def filter_employees():
    """Filter employees based on criteria"""
    try:
        filters = request.get_json() or {}
        logger.info(f"Filtering employees with criteria: {filters}")
        
        data_path = 'data/cleaned'
        employees = pd.read_csv(f'{data_path}/employee_info_cleaned.csv')
        
        # Apply filters
        if filters.get('employee_id'):
            employees = employees[employees['employee_id'] == filters['employee_id']]
        if filters.get('department'):
            employees = employees[employees['department'].str.contains(filters['department'], case=False, na=False)]
        if filters.get('role_level'):
            employees = employees[employees['role_level'] == filters['role_level']]
        if filters.get('name'):
            employees = employees[employees['name'].str.contains(filters['name'], case=False, na=False)]
        
        employees_list = employees.fillna('').to_dict('records')
        
        return jsonify({
            'success': True,
            'employees': employees_list,
            'count': len(employees_list),
            'filters_applied': filters
        })
    except Exception as e:
        logger.error(f"Error filtering employees: {e}")
        return jsonify({'success': False, 'error': str(e), 'employees': []})


@app.route('/api/employee-skills/filter', methods=['POST'])
def filter_employee_skills():
    """Filter employee skills based on criteria"""
    try:
        filters = request.get_json() or {}
        logger.info(f"Filtering employee skills with criteria: {filters}")
        
        data_path = 'data/cleaned'
        skills = pd.read_csv(f'{data_path}/employee_skills_cleaned.csv')
        
        # Ánh xạ tên cột để chuẩn hóa (giống như trong load_employee_skills)
        column_mapping = {
            'employee_id': 'employee_id',
            'skill': 'skill_name',
            'skill_name': 'skill_name',
            'level': 'proficiency_level',
            'proficiency_level': 'proficiency_level',
            'years': 'years_experience',
            'years_experience': 'years_experience',
            'type': 'skill_type',
            'skill_type': 'skill_type'
        }
        skills = skills.rename(columns={k: v for k, v in column_mapping.items() if k in skills.columns})
        
        # Apply filters
        if filters.get('employee_id'):
            skills = skills[skills['employee_id'] == filters['employee_id']]
        if filters.get('skill_name'):
            skills = skills[skills['skill_name'].str.contains(filters['skill_name'], case=False, na=False)]
        if filters.get('skill'):  # Hỗ trợ cả 'skill' và 'skill_name'
            skills = skills[skills['skill_name'].str.contains(filters['skill'], case=False, na=False)]
        if filters.get('skill_type'):  # THÊM FILTER CHO SKILL_TYPE
            skills = skills[skills['skill_type'].str.contains(filters['skill_type'], case=False, na=False)]   
        if filters.get('proficiency_level'):
            skills = skills[skills['proficiency_level'] == filters['proficiency_level']]
        
        skills_list = skills.fillna('').to_dict('records')
        
        return jsonify({
            'success': True,
            'employee_skills': skills_list,
            'count': len(skills_list),
            'filters_applied': filters
        })
    except Exception as e:
        logger.error(f"Error filtering employee skills: {e}")
        return jsonify({'success': False, 'error': str(e), 'employee_skills': []})


@app.route('/api/tasks/filter', methods=['POST'])
def filter_tasks():
    """Filter tasks based on criteria"""
    try:
        filters = request.get_json() or {}
        logger.info(f"Filtering tasks with criteria: {filters}")
        
        data_path = 'data/cleaned'
        tasks = pd.read_csv(f'{data_path}/task_info_cleaned.csv')
        
        # Apply filters
        if filters.get('domain'):
            tasks = tasks[tasks['domain'].str.contains(filters['domain'], case=False, na=False)]
        if filters.get('priority'):
            tasks = tasks[tasks['priority'] == filters['priority']]
        if filters.get('status'):
            tasks = tasks[tasks['status'] == filters['status']]
        if filters.get('title'):
            tasks = tasks[tasks['title'].str.contains(filters['title'], case=False, na=False)]
        # Thêm filter theo complexity_score (tìm tasks có complexity tương tự)
        if filters.get('complexity_score'):
            target_complexity = int(filters['complexity_score'])
            # Tìm tasks có complexity_score trong khoảng ±2 điểm so với target
            tasks = tasks[
                (tasks['complexity_score'] >= target_complexity - 2) & 
                (tasks['complexity_score'] <= target_complexity + 2)
            ]
        
        tasks_list = tasks.fillna('').to_dict('records')
        
        return jsonify({
            'success': True,
            'tasks': tasks_list,
            'count': len(tasks_list),
            'filters_applied': filters
        })
    except Exception as e:
        logger.error(f"Error filtering tasks: {e}")
        return jsonify({'success': False, 'error': str(e), 'tasks': []})


@app.route('/api/task-requirements/filter', methods=['POST'])
def filter_task_requirements():
    """Filter task requirements based on criteria"""
    try:
        filters = request.get_json() or {}
        logger.info(f"Filtering task requirements with criteria: {filters}")
        
        data_path = 'data/cleaned'
        requirements = pd.read_csv(f'{data_path}/task_requirements_cleaned.csv')
        
        # Apply filters
        if filters.get('task_id'):
            requirements = requirements[requirements['task_id'] == filters['task_id']]
        if filters.get('skill_required'):
            requirements = requirements[requirements['skill_required'].str.contains(filters['skill_required'], case=False, na=False)]
        if filters.get('min_level'):
            requirements = requirements[requirements['min_level'] == filters['min_level']]
        
        requirements_list = requirements.fillna('').to_dict('records')
        
        return jsonify({
            'success': True,
            'task_requirements': requirements_list,
            'count': len(requirements_list),
            'filters_applied': filters
        })
    except Exception as e:
        logger.error(f"Error filtering task requirements: {e}")
        return jsonify({'success': False, 'error': str(e), 'task_requirements': []})


@app.route('/api/task-assignments/filter', methods=['POST'])
def filter_task_assignments():
    """Filter task assignments based on criteria"""
    try:
        filters = request.get_json() or {}
        logger.info(f"Filtering task assignments with criteria: {filters}")
        
        data_path = 'data/cleaned'
        assignments = pd.read_csv(f'{data_path}/task_assignments_cleaned.csv')
        
        # Apply filters
        if filters.get('employee_id'):
            assignments = assignments[assignments['employee_id'] == filters['employee_id']]
        if filters.get('task_id'):
            assignments = assignments[assignments['task_id'] == filters['task_id']]
        if filters.get('status'):
            assignments = assignments[assignments['status'] == filters['status']]
        # Thêm filter theo quality_rating để tìm tasks có performance tốt
        if filters.get('min_quality_rating'):
            min_rating = float(filters['min_quality_rating'])
            assignments = assignments[assignments['quality_rating'] >= min_rating]
        
        assignments_list = assignments.fillna('').to_dict('records')
        
        return jsonify({
            'success': True,
            'task_assignments': assignments_list,
            'count': len(assignments_list),
            'filters_applied': filters
        })
    except Exception as e:
        logger.error(f"Error filtering task assignments: {e}")
        return jsonify({'success': False, 'error': str(e), 'task_assignments': []})


# ==================== API ENDPOINTS ====================

@app.route('/api/info', methods=['GET'])
def get_info():
    """Get database information"""
    logger.info("GET /api/info - Database info requested")
    return jsonify(load_database_info())


@app.route('/api/employees', methods=['GET'])
def get_employees():
    """Get all employees"""
    logger.info("GET /api/employees - Employee list requested")
    return jsonify(load_employees())


@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """Get all tasks"""
    logger.info("GET /api/tasks - Task list requested")
    return jsonify(load_tasks())


@app.route('/api/employee-skills', methods=['GET'])
def get_employee_skills():
    """Get all employee skills"""
    logger.info("GET /api/employee-skills - Employee skills requested")
    return jsonify(load_employee_skills())


@app.route('/api/task-requirements', methods=['GET'])
def get_task_requirements():
    """Get all task requirements"""
    logger.info("GET /api/task-requirements - Task requirements requested")
    return jsonify(load_task_requirements())


@app.route('/api/task-assignments', methods=['GET'])
def get_task_assignments():
    """Get all task assignments"""
    logger.info("GET /api/task-assignments - Task assignments requested")
    return jsonify(load_task_assignments())


@app.route('/api/recommend', methods=['POST'])
def recommend():
    """
    Get employee recommendations for a new task
    
    Request body:
    {
        "title": "Task title",
        "description": "Task description",
        "domain": "backend",
        "priority": "high",
        "estimated_hours": 100,
        "required_role_level": "senior",
        "complexity_score": 8,
        "deadline": "2025-12-15",
        "tags": "microservices,payment",
        "required_skills": [
            {
                "skill": "java",
                "required": true,
                "importance": 5,
                "min_level": "mid",
                "years_experience_required": 3
            }
        ]
    }
    """
    
    if recommender is None:
        return jsonify({
            'success': False,
            'error': 'Recommender not initialized'
        }), 500
    
    try:
        # Get request data
        task_data = request.get_json()
        
        if not task_data:
            return jsonify({
                'success': False,
                'error': 'No task data provided'
            }), 400
        
        logger.info(f"POST /api/recommend - New task: {task_data.get('title', 'Unknown')}")
        
        # Validate required fields
        required_fields = [
            'title', 'description', 'domain', 'priority',
            'estimated_hours', 'required_role_level', 'complexity_score',
            'deadline', 'required_skills'
        ]
        
        missing_fields = [field for field in required_fields if field not in task_data]
        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Validate required_skills format
        if not isinstance(task_data['required_skills'], list):
            return jsonify({
                'success': False,
                'error': 'required_skills must be a list'
            }), 400
        
        if len(task_data['required_skills']) == 0:
            return jsonify({
                'success': False,
                'error': 'At least one required skill must be provided'
            }), 400
        
        # Get recommendations with explanations
        result = recommender.recommend_with_explanations(
            new_task=task_data,
            top_k=2
        )
        
        logger.info(f"✓ Recommendations generated: {result.get('total_recommendations', 0)} employees")
        
        return jsonify(result)
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
        
    except Exception as e:
        logger.error(f"Error generating recommendations: {e}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'recommender_ready': recommender is not None,
        'timestamp': datetime.now().isoformat()
    })


@app.route('/', methods=['GET'])
def root():
    """Root endpoint - API documentation"""
    return jsonify({
        'name': 'Employee Task Recommendation API',
        'version': '1.0',
        'endpoints': {
            'GET /api/info': 'Get database statistics',
            'GET /api/employees': 'Get all employees',
            'GET /api/tasks': 'Get all tasks',
            'GET /api/employee-skills': 'Get all employee skills',
            'GET /api/task-requirements': 'Get all task requirements',
            'GET /api/task-assignments': 'Get all task assignments',
            'POST /api/employees/filter': 'Filter employees',
            'POST /api/employee-skills/filter': 'Filter employee skills',
            'POST /api/tasks/filter': 'Filter tasks',
            'POST /api/task-requirements/filter': 'Filter task requirements',
            'POST /api/task-assignments/filter': 'Filter task assignments',
            'POST /api/recommend': 'Get employee recommendations for new task',
            'GET /api/health': 'Health check'
        },
        'status': 'running'
    })


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


# ==================== MAIN ====================

if __name__ == '__main__':
    print("\n" + "="*80)
    print("🚀 EMPLOYEE TASK RECOMMENDATION API")
    print("="*80)
    print(f"📍 Server starting at: http://localhost:5000")
    print(f"📊 API Endpoints:")
    print(f"   • GET  http://localhost:5000/api/info")
    print(f"   • GET  http://localhost:5000/api/employees")
    print(f"   • GET  http://localhost:5000/api/tasks")
    print(f"   • GET  http://localhost:5000/api/employee-skills")
    print(f"   • GET  http://localhost:5000/api/task-requirements")
    print(f"   • GET  http://localhost:5000/api/task-assignments")
    print(f"   • POST http://localhost:5000/api/employees/filter")
    print(f"   • POST http://localhost:5000/api/employee-skills/filter")
    print(f"   • POST http://localhost:5000/api/tasks/filter")
    print(f"   • POST http://localhost:5000/api/task-requirements/filter")
    print(f"   • POST http://localhost:5000/api/task-assignments/filter")
    print(f"   • POST http://localhost:5000/api/recommend")
    print(f"   • GET  http://localhost:5000/api/health")
    print("="*80)
    print(f"✓ Recommender Status: {'Ready' if recommender else 'Not Ready'}")
    print(f"✓ CORS Enabled: Yes (Frontend communication enabled)")
    print("="*80 + "\n")
    
    # Run Flask app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False  # Avoid double initialization
    )