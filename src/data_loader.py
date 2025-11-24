"""
data_loader.py
Purpose: Load and validate all CSV files
Usage: from src.data_loader import DataLoader
"""

import pandas as pd
import os
from typing import Dict, Tuple


class DataLoader:
    """
    Handles loading and basic validation of all dataset files
    """
    
    def __init__(self, data_dir: str = 'data'):
        """
        Initialize DataLoader
        
        Args:
            data_dir: Directory containing CSV files
        """
        self.data_dir = data_dir
        self.required_files = {
            'task_info': 'task_info.csv',
            'task_assignments': 'task_assignments.csv',
            'task_requirements': 'task_requirements.csv',
            'employee_info': 'employee_info.csv',
            'employee_skills': 'employee_skills.csv'
        }
        # Optional files (won't raise error if missing)
        self.optional_files = {
            'test': 'test.csv'
        }
        
    def load_all(self) -> Dict[str, pd.DataFrame]:
        """
        Load all required CSV files (and optional files if available)
        
        Returns:
            Dictionary with dataset names as keys and DataFrames as values
        """
        datasets = {}
        
        # Load required files
        for name, filename in self.required_files.items():
            filepath = os.path.join(self.data_dir, filename)
            
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"Required file not found: {filepath}")
            
            try:
                df = pd.read_csv(filepath)
                datasets[name] = df
                print(f"✓ Loaded {name}: {df.shape}")
            except Exception as e:
                raise Exception(f"Error loading {filename}: {str(e)}")
        
        # Load optional files (don't raise error if missing)
        for name, filename in self.optional_files.items():
            filepath = os.path.join(self.data_dir, filename)
            
            if os.path.exists(filepath):
                try:
                    df = pd.read_csv(filepath)
                    datasets[name] = df
                    print(f"✓ Loaded {name} (optional): {df.shape}")
                except Exception as e:
                    print(f"⚠ Warning: Could not load optional file {filename}: {str(e)}")
            else:
                print(f"ℹ Optional file not found: {filename} (skipping)")
        
        # Validate loaded data
        self._validate_datasets(datasets)
        
        return datasets
    
    def _validate_datasets(self, datasets: Dict[str, pd.DataFrame]) -> None:
        """
        Validate that required columns exist and data quality is acceptable
        
        Args:
            datasets: Dictionary of loaded DataFrames
        """
        # Required columns for each dataset
        required_columns = {
            'task_info': ['task_id', 'title', 'description', 'domain', 'priority', 
                         'estimated_hours', 'required_role_level', 'complexity_score'],
            'task_assignments': ['task_id', 'employee_id', 'relevance_score'],
            'task_requirements': ['task_id', 'skill', 'required', 'importance'],
            'employee_info': ['employee_id', 'name', 'role_level', 'experience_years', 
                             'available_hours', 'avg_rating'],
            'employee_skills': ['employee_id', 'skill', 'level', 'years']
        }
        
        for name, df in datasets.items():
            if name not in required_columns:
                continue
                
            missing_cols = set(required_columns[name]) - set(df.columns)
            if missing_cols:
                raise ValueError(f"{name} missing required columns: {missing_cols}")
        
        # Check foreign key integrity
        task_ids = set(datasets['task_info']['task_id'])
        assignment_task_ids = set(datasets['task_assignments']['task_id'])
        invalid_tasks = assignment_task_ids - task_ids
        
        if invalid_tasks:
            print(f"⚠ Warning: {len(invalid_tasks)} task_ids in assignments not found in task_info")
        
        employee_ids = set(datasets['employee_info']['employee_id'])
        assignment_emp_ids = set(datasets['task_assignments']['employee_id'])
        invalid_employees = assignment_emp_ids - employee_ids
        
        if invalid_employees:
            print(f"⚠ Warning: {len(invalid_employees)} employee_ids in assignments not found in employee_info")
        
        # Check value ranges
        relevance_scores = datasets['task_assignments']['relevance_score']
        if not ((relevance_scores >= 1) & (relevance_scores <= 5)).all():
            raise ValueError("relevance_score must be between 1 and 5")
            
        complexity_scores = datasets['task_info']['complexity_score']
        if not ((complexity_scores >= 1) & (complexity_scores <= 10)).all():
            raise ValueError("complexity_score must be between 1 and 5")
        
        print("✓ All datasets validated successfully")
    
    def get_dataset_summary(self, datasets: Dict[str, pd.DataFrame]) -> Dict:
        """
        Generate summary statistics for all datasets
        
        Args:
            datasets: Dictionary of DataFrames
            
        Returns:
            Dictionary with summary information
        """
        summary = {}
        
        for name, df in datasets.items():
            summary[name] = {
                'rows': len(df),
                'columns': len(df.columns),
                'missing_values': df.isnull().sum().sum(),
                'duplicate_rows': df.duplicated().sum()
            }
        
        # Additional statistics
        if 'task_assignments' in datasets:
            assignments = datasets['task_assignments']
            summary['statistics'] = {
                'total_tasks': len(datasets['task_info']) if 'task_info' in datasets else 0,
                'total_employees': len(datasets['employee_info']) if 'employee_info' in datasets else 0,
                'total_assignments': len(assignments),
                'avg_relevance_score': float(assignments['relevance_score'].mean()),
                'assignments_per_task': float(len(assignments) / len(datasets['task_info'])) if 'task_info' in datasets else 0
            }
        
        return summary


# Example usage
if __name__ == "__main__":
    # Initialize loader
    loader = DataLoader(data_dir='data')
    
    # Load all datasets
    datasets = loader.load_all()
    
    # Get summary
    summary = loader.get_dataset_summary(datasets)
    
    print("\n" + "="*60)
    print("DATASET SUMMARY")
    print("="*60)
    
    for name, info in summary.items():
        if name != 'statistics':
            print(f"\n{name}:")
            for key, value in info.items():
                print(f"  {key}: {value}")
    
    if 'statistics' in summary:
        print(f"\nOverall Statistics:")
        for key, value in summary['statistics'].items():
            print(f"  {key}: {value}")