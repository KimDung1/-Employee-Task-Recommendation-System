"""
recommender.py
Purpose: Production inference - recommend top K employees for new tasks
Usage: python recommender.py test_tasks/new_task.json
"""

import pandas as pd
import numpy as np
import pickle
import joblib
import json
import sys
import os

# Import existing classes
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from feature_engineer import FeatureEngineer


class Recommender:
    """
    Production inference engine for employee recommendations
    Uses FeatureEngineer to generate features (DRY principle)
    """
    
    def __init__(self, model_path: str = 'models/recommender.joblib',
                 data_path: str = 'data/cleaned'):
        """Initialize recommender with trained model and reference data"""
        
        # Load model and features
        self.model = joblib.load(model_path)
        feature_path = model_path.replace('.joblib', '_features.pkl')
        self.feature_names = joblib.load(feature_path)
        
        # Initialize feature engineer (reuse existing logic!)
        self.feature_engineer = FeatureEngineer()
        
        # Load the TRAINED TF-IDF vectorizer (don't fit new one!)
        artifacts_path = 'models/artifacts'
        with open(f'{artifacts_path}/tfidf_vectorizer.pkl', 'rb') as f:
            self.feature_engineer.tfidf_vectorizer = pickle.load(f)
        
        # Load reference data
        self.employee_info = pd.read_csv(f'{data_path}/employee_info_cleaned.csv')
        self.employee_skills = pd.read_csv(f'{data_path}/employee_skills_cleaned.csv')
        self.task_info = pd.read_csv(f'{data_path}/task_info_cleaned.csv')
        self.task_assignments = pd.read_csv(f'{data_path}/task_assignments_cleaned.csv')
        self.task_requirements = pd.read_csv(f'{data_path}/task_requirements_cleaned.csv')
        
        print(f"✓ Recommender initialized")
        print(f"  Model: {model_path}")
        print(f"  Features: {len(self.feature_names)}")
        print(f"  Employees: {len(self.employee_info)}")
    
    def recommend(self, new_task: dict, top_k: int = 5) -> list:
        """
        Recommend top K employees for a new task
        
        Args:
            new_task: Task dictionary from JSON
            top_k: Number of recommendations
            
        Returns:
            List of top K employee recommendations
        """
        
        # Validate input
        self._validate_task(new_task)
        
        # Get available employees
        available_employees = self.employee_info[
            self.employee_info['available_hours'] > 0
        ].copy()
        
        if len(available_employees) == 0:
            return []
        
        # Convert new_task to temporary datasets
        temp_datasets = self._prepare_temp_datasets(new_task, available_employees)
        
        # Generate features using FeatureEngineer (reuse existing code!)
        feature_matrix = self.feature_engineer.generate_all_features(temp_datasets)
        
        # Extract features (drop task_id, employee_id, relevance_score)
        X = feature_matrix[[col for col in feature_matrix.columns 
                           if col in self.feature_names]]
        
        # Ensure all features exist
        for feature in self.feature_names:
            if feature not in X.columns:
                X[feature] = 0
        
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
        
        # Add rank and return top K
        recommendations = []
        for rank, result in enumerate(results[:top_k], 1):
            recommendations.append({'rank': rank, **result})
        
        return recommendations
    
    def _validate_task(self, task: dict):
        """Validate required task fields"""
        required = [
            'task_id', 'title', 'description', 'domain', 'priority',
            'estimated_hours', 'required_role_level', 'complexity_score',
            'deadline', 'tags', 'required_skills'
        ]
        
        for field in required:
            if field not in task:
                raise ValueError(f"Missing required field: {field}")
        
        if not (1 <= task['complexity_score'] <= 10):
            raise ValueError("complexity_score must be 1-10")
        
        if task['estimated_hours'] <= 0:
            raise ValueError("estimated_hours must be > 0")
    
    def _prepare_temp_datasets(self, new_task: dict, available_employees: pd.DataFrame) -> dict:
        """
        Prepare temporary datasets that mimic training data structure
        This allows FeatureEngineer to work without modification
        """
        
        # Create task_info with single new task
        task_info_temp = pd.DataFrame([{
            'task_id': new_task['task_id'],
            'title': new_task['title'].lower(),
            'description': new_task['description'].lower(),
            'domain': new_task['domain'].lower(),
            'priority': new_task['priority'].lower(),
            'estimated_hours': float(new_task['estimated_hours']),
            'required_role_level': new_task['required_role_level'].lower(),
            'complexity_score': int(new_task['complexity_score']),
            'deadline': new_task['deadline'],
            'tags': new_task['tags'].lower()
        }])
        
        # Create task_requirements from required_skills
        task_requirements_temp = []
        for skill in new_task['required_skills']:
            task_requirements_temp.append({
                'task_id': new_task['task_id'],
                'skill': skill['skill'].lower(),
                'required': skill['required'],
                'importance': skill['importance'],
                'min_level': skill['min_level'].lower(),
                'years_experience_required': skill['years_experience_required']
            })
        task_requirements_temp = pd.DataFrame(task_requirements_temp)
        
        # Create task_assignments for all available employees
        # (temporary assignments with dummy relevance_score)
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


def main():
    """Command line interface"""
    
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
    
    with open(task_file, 'r') as f:
        new_task = json.load(f)
    
    print("\n" + "="*80)
    print("EMPLOYEE RECOMMENDATION")
    print("="*80)
    print(f"\nTask: {new_task['title']}")
    print(f"Domain: {new_task['domain']}")
    print(f"Priority: {new_task['priority']}")
    print(f"Complexity: {new_task['complexity_score']}/5")
    print(f"Estimated Hours: {new_task['estimated_hours']}")
    
    # Initialize and recommend
    print("\nInitializing recommender...")
    recommender = Recommender()
    
    print(f"\nGenerating top {top_k} recommendations...")
    recommendations = recommender.recommend(new_task, top_k=top_k)
    
    # Display results
    print("\n" + "="*80)
    print(f"TOP {top_k} RECOMMENDED EMPLOYEES")
    print("="*80)
    
    if not recommendations:
        print("\nNo available employees found.")
    else:
        for rec in recommendations:
            print(f"\n[Rank {rec['rank']}]")
            print(f"  Employee: {rec['employee_name']} ({rec['employee_id']})")
            print(f"  Predicted Relevance: {rec['predicted_relevance']:.2f}/5.0")
            print(f"  Department: {rec['department']}")
            print(f"  Role: {rec['role_level']}")
            print(f"  Experience: {rec['experience_years']} years")
            print(f"  Available Hours: {rec['available_hours']}")
            print(f"  Avg Rating: {rec['avg_rating']:.1f}/5.0")
    
    # Save results
    output_file = task_file.replace('.json', '_recommendations.json')
    with open(output_file, 'w') as f:
        json.dump({
            'task_id': new_task['task_id'],
            'task_title': new_task['title'],
            'recommendations': recommendations
        }, f, indent=2)
    
    print(f"\n✓ Results saved to: {output_file}")
    print("\n" + "="*80)


if __name__ == "__main__":
    main()