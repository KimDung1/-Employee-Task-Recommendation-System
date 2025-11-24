"""
data_preprocessor.py
Purpose: Clean, normalize, and prepare data for feature engineering
Usage: from src.data_preprocessor import DataPreprocessor
"""

import pandas as pd
import numpy as np
from typing import Dict, List
import re


class DataPreprocessor:
    """
    Handles data cleaning, normalization, and preparation
    """
    
    def __init__(self):
        """Initialize DataPreprocessor"""
        self.encoding_maps = {
            'priority_map': {'high': 3, 'medium': 2, 'low': 1},
            'role_map': {'senior': 3, 'mid': 2, 'junior': 1}
        }
    
    def preprocess_all(self, datasets: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
        """
        Preprocess all datasets
        
        Args:
            datasets: Dictionary of raw DataFrames
            
        Returns:
            Dictionary of cleaned DataFrames
        """
        cleaned = {}
        
        print("\n" + "="*60)
        print("DATA PREPROCESSING")
        print("="*60)
        
        # Preprocess each dataset
        if 'task_info' in datasets:
            cleaned['task_info'] = self._preprocess_task_info(datasets['task_info'])
        
        if 'task_assignments' in datasets:
            cleaned['task_assignments'] = self._preprocess_task_assignments(datasets['task_assignments'])
        
        if 'task_requirements' in datasets:
            cleaned['task_requirements'] = self._preprocess_task_requirements(datasets['task_requirements'])
        
        if 'employee_info' in datasets:
            cleaned['employee_info'] = self._preprocess_employee_info(datasets['employee_info'])
        
        if 'employee_skills' in datasets:
            cleaned['employee_skills'] = self._preprocess_employee_skills(datasets['employee_skills'])
        
        # Validate relationships after cleaning
        self._validate_relationships(cleaned)
        
        print("\n✓ All datasets preprocessed successfully")
        
        return cleaned
    
    def _preprocess_task_info(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean task_info dataset"""
        print("\nPreprocessing task_info...")
        
        df = df.copy()
        original_len = len(df)
        
        # Convert date columns
        if 'deadline' in df.columns:
            df['deadline'] = pd.to_datetime(df['deadline'], errors='coerce')
        
        # Normalize text fields
        df['domain'] = df['domain'].astype(str).str.strip().str.lower()
        df['priority'] = df['priority'].astype(str).str.strip().str.lower()
        df['required_role_level'] = df['required_role_level'].astype(str).str.strip().str.lower()
        df['title'] = df['title'].astype(str).str.strip().str.lower()
        df['description'] = df['description'].astype(str).str.strip().str.lower()
        
        if 'tags' in df.columns:
            df['tags'] = df['tags'].astype(str).str.strip().str.lower()
        
        # Handle missing values
        if df['estimated_hours'].isnull().any():
            median_hours = df['estimated_hours'].median()
            df['estimated_hours'].fillna(median_hours, inplace=True)
            print(f"  Filled {df['estimated_hours'].isnull().sum()} missing estimated_hours with median: {median_hours}")
        
        if df['complexity_score'].isnull().any():
            mode_complexity = df['complexity_score'].mode()[0]
            df['complexity_score'].fillna(mode_complexity, inplace=True)
            print(f"  Filled missing complexity_score with mode: {mode_complexity}")
        
        # Ensure correct data types
        df['complexity_score'] = df['complexity_score'].astype(int)
        df['estimated_hours'] = df['estimated_hours'].astype(float)
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['task_id'], keep='first')
        removed = original_len - len(df)
        if removed > 0:
            print(f"  Removed {removed} duplicate tasks")
        
        # Validate value ranges
        df = df[(df['complexity_score'] >= 1) & (df['complexity_score'] <= 10)]
        df = df[df['estimated_hours'] > 0]
        
        print(f"✓ task_info: {len(df)} tasks cleaned")
        
        return df
    
    def _preprocess_task_assignments(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean task_assignments dataset"""
        print("\nPreprocessing task_assignments...")
        
        df = df.copy()
        original_len = len(df)
        
        # Remove duplicates (same task + employee)
        df = df.drop_duplicates(subset=['task_id', 'employee_id'], keep='first')
        removed = original_len - len(df)
        print(f"Sau khi xoa  {removed}")
        if removed > 0:
            print(f"  Removed {removed} duplicate assignments")
        
        # Ensure correct data types
        df['relevance_score'] = df['relevance_score'].astype(int)
        
        if 'quality_rating' in df.columns:
            df['quality_rating'] = df['quality_rating'].astype(float)
        
        if 'actual_hours' in df.columns:
            df['actual_hours'] = df['actual_hours'].astype(float)
        print(f"Sau khi xu ly 1  {len(df)}")
        # Validate value ranges
        df = df[(df['relevance_score'] >= 1) & (df['relevance_score'] <= 5)]
        
        if 'quality_rating' in df.columns:
            df = df[(df['quality_rating'] >= 0) & (df['quality_rating'] <= 5)]
        print(f"Sau khi xu ly 2  {len(df)}")
        # Normalize text fields
        if 'role_on_task' in df.columns:
            df['role_on_task'] = df['role_on_task'].astype(str).str.strip()
        print(f"Sau khi xu ly 3  {len(df)}")
        print(f"✓ task_assignments: {len(df)} assignments cleaned")
        
        return df
    
    def _preprocess_task_requirements(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean task_requirements dataset"""
        print("\nPreprocessing task_requirements...")
        
        df = df.copy()
        original_len = len(df)
        
        # Normalize skill names
        df['skill'] = df['skill'].astype(str).str.strip().str.lower()
        df['min_level'] = df['min_level'].astype(str).str.strip().str.lower()
        
        # Ensure correct data types
        df['required'] = df['required'].astype(bool)
        df['importance'] = df['importance'].astype(int)
        df['years_experience_required'] = df['years_experience_required'].astype(int)
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['task_id', 'skill'], keep='first')
        removed = original_len - len(df)
        if removed > 0:
            print(f"  Removed {removed} duplicate requirements")
        
        # Validate ranges
        df = df[(df['importance'] >= 1) & (df['importance'] <= 5)]
        df = df[df['years_experience_required'] >= 0]
        
        print(f"✓ task_requirements: {len(df)} requirements cleaned")
        
        return df
    
    def _preprocess_employee_info(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean employee_info dataset"""
        print("\nPreprocessing employee_info...")
        
        df = df.copy()
        original_len = len(df)
        
        # Normalize text fields
        df['role_level'] = df['role_level'].astype(str).str.strip().str.lower()
        df['department'] = df['department'].astype(str).str.strip()
        df['name'] = df['name'].astype(str).str.strip()
        
        if 'title' in df.columns:
            df['title'] = df['title'].astype(str).str.strip()
        
        # Ensure correct data types
        df['experience_years'] = df['experience_years'].astype(int)
        df['current_workload'] = df['current_workload'].astype(int)
        df['available_hours'] = df['available_hours'].astype(int)
        df['avg_rating'] = df['avg_rating'].astype(float)
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['employee_id'], keep='first')
        removed = original_len - len(df)
        if removed > 0:
            print(f"  Removed {removed} duplicate employees")
        
        # Validate ranges
        df = df[df['experience_years'] >= 0]
        df = df[df['current_workload'] >= 0]
        df = df[df['available_hours'] >= 0]
        df = df[(df['avg_rating'] >= 0) & (df['avg_rating'] <= 5)]
        
        print(f"✓ employee_info: {len(df)} employees cleaned")
        
        return df
    
    def _preprocess_employee_skills(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean employee_skills dataset"""
        print("\nPreprocessing employee_skills...")
        
        df = df.copy()
        original_len = len(df)
        
        # Normalize skill names
        df['skill'] = df['skill'].astype(str).str.strip().str.lower()
        df['skill_type'] = df['skill_type'].astype(str).str.strip().str.lower()
        
        # Ensure correct data types
        df['level'] = pd.to_numeric(df['level'], errors='coerce')
        df['years'] = pd.to_numeric(df['years'], errors='coerce')
        
        # Remove rows with invalid numeric values
        df = df.dropna(subset=['level', 'years'])
        
        # Convert to integers
        df['level'] = df['level'].astype(int)
        df['years'] = df['years'].astype(int)
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['employee_id', 'skill'], keep='first')
        removed = original_len - len(df)
        if removed > 0:
            print(f"  Removed {removed} duplicate skills")
        
        # Validate ranges
        df = df[(df['level'] >= 1) & (df['level'] <= 5)]
        df = df[df['years'] >= 0]
        
        print(f"✓ employee_skills: {len(df)} skill records cleaned")
        
        return df
    
    def _validate_relationships(self, datasets: Dict[str, pd.DataFrame]) -> None:
        """Validate foreign key relationships between datasets"""
        print("\nValidating relationships...")
        
        if 'task_info' in datasets and 'task_assignments' in datasets:
            task_ids = set(datasets['task_info']['task_id'])
            assignment_task_ids = set(datasets['task_assignments']['task_id'])
            invalid = assignment_task_ids - task_ids
            
            if invalid:
                print(f"  ⚠ Warning: {len(invalid)} invalid task_ids in assignments")
                # Remove invalid assignments
                datasets['task_assignments'] = datasets['task_assignments'][
                    datasets['task_assignments']['task_id'].isin(task_ids)
                ]
        
        if 'employee_info' in datasets and 'task_assignments' in datasets:
            employee_ids = set(datasets['employee_info']['employee_id'])
            assignment_emp_ids = set(datasets['task_assignments']['employee_id'])
            invalid = assignment_emp_ids - employee_ids
            
            if invalid:
                print(f"  ⚠ Warning: {len(invalid)} invalid employee_ids in assignments")
                # Remove invalid assignments
                datasets['task_assignments'] = datasets['task_assignments'][
                    datasets['task_assignments']['employee_id'].isin(employee_ids)
                ]
        
        print("✓ Relationship validation complete")
    
    def save_cleaned_data(self, datasets: Dict[str, pd.DataFrame], output_dir: str = 'data/cleaned') -> None:
        """
        Save cleaned datasets to CSV files
        
        Args:
            datasets: Dictionary of cleaned DataFrames
            output_dir: Directory to save cleaned files
        """
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        print(f"\nSaving cleaned data to {output_dir}/...")
        
        for name, df in datasets.items():
            filepath = os.path.join(output_dir, f"{name}_cleaned.csv")
            df.to_csv(filepath, index=False)
            print(f"✓ Saved {name}_cleaned.csv ({len(df)} rows)")
        
        print("\n✓ All cleaned data saved")
    
    def get_encoding_maps(self) -> Dict:
        """
        Get encoding maps for categorical variables
        
        Returns:
            Dictionary with encoding mappings
        """
        return self.encoding_maps


# Example usage
if __name__ == "__main__":
    from data_loader import DataLoader
    
    # Load raw data
    loader = DataLoader(data_dir='data')
    raw_datasets = loader.load_all()
    
    # Preprocess data
    preprocessor = DataPreprocessor()
    cleaned_datasets = preprocessor.preprocess_all(raw_datasets)
    
    # Save cleaned data
    preprocessor.save_cleaned_data(cleaned_datasets, output_dir='data/cleaned')
    
    # Show summary
    print("\n" + "="*60)
    print("PREPROCESSING SUMMARY")
    print("="*60)
    
    for name, df in cleaned_datasets.items():
        print(f"\n{name}:")
        print(f"  Rows: {len(df)}")
        print(f"  Columns: {len(df.columns)}")
        print(f"  Missing values: {df.isnull().sum().sum()}")