"""
feature_engineer.py
Purpose: Generate all features for ML model
Usage: from src.feature_engineer import FeatureEngineer
"""

import pandas as pd
import numpy as np
import re
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from typing import Dict, Tuple


class FeatureEngineer:
    """
    Generates all features for employee recommendation model
    """
    
    def __init__(self):
        self.priority_map = {'high': 3, 'medium': 2, 'low': 1}
        self.role_map = {'senior': 3, 'mid': 2, 'junior': 1}
        self.tfidf_vectorizer = None
        
    def generate_all_features(self, datasets: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Generate complete feature matrix from all datasets
        
        Args:
            datasets: Dictionary of cleaned DataFrames
            
        Returns:
            Complete feature matrix with all engineered features
        """
        print("\n" + "="*60)
        print("FEATURE ENGINEERING")
        print("="*60)
        
        # Extract datasets
        task_info = datasets['task_info']
        task_assignments = datasets['task_assignments']
        task_requirements = datasets['task_requirements']
        employee_info = datasets['employee_info']
        employee_skills = datasets['employee_skills']
        
        # 1. Generate basic features
        task_info = self._add_task_features(task_info)
        employee_info = self._add_employee_features(employee_info)
        
        # 2. Generate TF-IDF features
        tfidf_features = self._generate_tfidf_features(task_info)
        
        # 3. Generate skill matching features
        skill_features = self._generate_skill_features(
            task_assignments, task_requirements, employee_skills
        )
        
        # 4. Generate historical features
        historical_features = self._generate_historical_features(
            task_assignments, task_info
        )
        
        # 5. Generate interaction features
        interaction_features = self._generate_interaction_features(
            task_assignments, task_info, employee_info
        )
        
        # 6. Merge all features
        final_df = self._merge_all_features(
            task_assignments, task_info, employee_info,
            skill_features, historical_features, tfidf_features, interaction_features
        )
        
        print(f"\n✓ Feature engineering complete: {final_df.shape}")
        return final_df
    
    def _add_task_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add basic task features"""
        df = df.copy()
        
        df['priority_encoded'] = df['priority'].map(self.priority_map)
        df['role_level_encoded'] = df['required_role_level'].map(self.role_map)
        
        reference_date = pd.to_datetime('2024-12-01')
        df['days_until_deadline'] = (pd.to_datetime(df['deadline']) - reference_date).dt.days
        df['is_urgent'] = (df['days_until_deadline'] <= 7).astype(int)
        df['complexity_per_hour'] = df['complexity_score'] / (df['estimated_hours'] + 1)
        
        if 'tags' in df.columns:
            df['num_tags'] = df['tags'].str.split(',').str.len()
        
        domain_dummies = pd.get_dummies(df['domain'], prefix='domain')
        df = pd.concat([df, domain_dummies], axis=1)
        
        return df
    
    def _add_employee_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add basic employee features"""
        df = df.copy()
        
        df['role_level_encoded'] = df['role_level'].map(self.role_map)
        df['capacity_ratio'] = df['available_hours'] / (df['available_hours'] + df['current_workload'])
        df['is_senior'] = (df['role_level'] == 'senior').astype(int)
        df['is_experienced'] = (df['experience_years'] >= 5).astype(int)
        df['high_performer'] = (df['avg_rating'] >= 4.5).astype(int)
        
        dept_dummies = pd.get_dummies(df['department'], prefix='dept')
        df = pd.concat([df, dept_dummies], axis=1)
        
        return df
    
    def _generate_tfidf_features(self, task_info: pd.DataFrame) -> pd.DataFrame:
        """Generate TF-IDF features from task descriptions"""
        combined_text = (task_info['title'] + ' ' + task_info['description']).apply(
            lambda x: re.sub(r'[^a-zA-Z0-9\s]', ' ', str(x).lower())
        )
        
        # Check if vectorizer is already fitted (for inference)
        if self.tfidf_vectorizer is None:
            # Training mode: fit new vectorizer
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=50, min_df=2, max_df=0.8, 
                stop_words='english', ngram_range=(1, 2), sublinear_tf=True
            )
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(combined_text)
        else:
            # Inference mode: use pre-fitted vectorizer
            tfidf_matrix = self.tfidf_vectorizer.transform(combined_text)
        
        tfidf_df = pd.DataFrame(
            tfidf_matrix.toarray(),
            columns=[f'tfidf_{i}' for i in range(tfidf_matrix.shape[1])]
        )
        tfidf_df['task_id'] = task_info['task_id'].values
        
        return tfidf_df
    
    def _generate_skill_features(self, task_assignments: pd.DataFrame, 
                                  task_requirements: pd.DataFrame,
                                  employee_skills: pd.DataFrame) -> pd.DataFrame:
        """Generate skill matching features"""
        features_list = []
        
        for _, row in task_assignments.iterrows():
            features = self._calculate_skill_match(
                row['task_id'], row['employee_id'],
                task_requirements, employee_skills
            )
            features['task_id'] = row['task_id']
            features['employee_id'] = row['employee_id']
            features_list.append(features)
        
        return pd.DataFrame(features_list)
    
    def _calculate_skill_match(self, task_id: str, employee_id: str,
                               task_requirements: pd.DataFrame,
                               employee_skills: pd.DataFrame) -> Dict:
        """Calculate skill matching score between task and employee"""
        required = task_requirements[task_requirements['task_id'] == task_id]
        emp_skills = employee_skills[employee_skills['employee_id'] == employee_id]
        
        if len(required) == 0 or len(emp_skills) == 0:
            return self._empty_skill_features()
        
        merged = required.merge(emp_skills[['skill', 'level', 'years']], 
                               on='skill', how='left')
        merged['level'] = pd.to_numeric(merged['level'], errors='coerce')
        merged['years'] = pd.to_numeric(merged['years'], errors='coerce')
        
        features = {}
        features['skill_exact_match_count'] = merged['level'].notna().sum()
        features['skill_exact_match_ratio'] = features['skill_exact_match_count'] / len(required)
        
        critical = merged[merged['required'] == True]
        features['skill_critical_skills_met'] = critical['level'].notna().sum()
        features['skill_critical_skills_ratio'] = (
            features['skill_critical_skills_met'] / len(critical) if len(critical) > 0 else 1.0
        )
        
        min_level_map = {'senior': 5, 'mid': 3, 'junior': 1}
        merged['min_level_numeric'] = merged['min_level'].map(min_level_map).fillna(3)
        merged['level_diff'] = merged['level'].fillna(0) - merged['min_level_numeric']
        features['skill_avg_level_surplus'] = merged['level_diff'].mean()
        features['skill_min_level_deficit'] = merged['level_diff'].min()
        
        merged['exp_diff'] = merged['years'].fillna(0) - merged['years_experience_required']
        features['skill_avg_exp_surplus'] = merged['exp_diff'].mean()
        
        merged['skill_score'] = merged['level'].fillna(0) * merged['importance'] / 5.0
        features['skill_weighted_skill_score'] = merged['skill_score'].sum()
        
        features['skill_backend_skill_count'] = (emp_skills['skill_type'] == 'backend').sum()
        features['skill_frontend_skill_count'] = (emp_skills['skill_type'] == 'frontend').sum()
        features['skill_total_employee_skills'] = len(emp_skills)
        
        return features
    
    def _empty_skill_features(self) -> Dict:
        """Return default values for empty skill features"""
        return {
            'skill_exact_match_count': 0, 'skill_exact_match_ratio': 0,
            'skill_critical_skills_met': 0, 'skill_critical_skills_ratio': 0,
            'skill_avg_level_surplus': 0, 'skill_min_level_deficit': 0,
            'skill_avg_exp_surplus': 0, 'skill_weighted_skill_score': 0,
            'skill_backend_skill_count': 0, 'skill_frontend_skill_count': 0,
            'skill_total_employee_skills': 0
        }
    
    def _generate_historical_features(self, task_assignments: pd.DataFrame,
                                      task_info: pd.DataFrame) -> pd.DataFrame:
        """Generate historical performance features"""
        features_list = []
        
        for _, row in task_assignments.iterrows():
            features = self._calculate_historical_performance(
                row['employee_id'], row['task_id'],
                task_assignments, task_info
            )
            features['task_id'] = row['task_id']
            features['employee_id'] = row['employee_id']
            features_list.append(features)
        
        return pd.DataFrame(features_list)
    
    def _calculate_historical_performance(self, employee_id: str, exclude_task_id: str,
                                          task_assignments: pd.DataFrame,
                                          task_info: pd.DataFrame) -> Dict:
        """Calculate historical performance metrics for employee"""
        history = task_assignments[
            (task_assignments['employee_id'] == employee_id) &
            (task_assignments['task_id'] != exclude_task_id)
        ]
        
        if len(history) == 0:
            return self._empty_historical_features()
        
        features = {}
        features['hist_past_assignments'] = len(history)
        features['hist_avg_relevance'] = history['relevance_score'].mean()
        features['hist_avg_quality'] = history['quality_rating'].mean() if 'quality_rating' in history.columns else 3.5
        
        history_merged = history.merge(task_info[['task_id', 'estimated_hours', 'domain']], 
                                       on='task_id', how='left')
        
        if 'actual_hours' in history.columns:
            history_merged['hour_ratio'] = history_merged['actual_hours'] / (history_merged['estimated_hours'] + 0.1)
            features['hist_avg_hour_accuracy'] = history_merged['hour_ratio'].mean()
        else:
            features['hist_avg_hour_accuracy'] = 1.0
        
        features['hist_success_rate'] = (history['quality_rating'] >= 4.0).mean() if 'quality_rating' in history.columns else 0.5
        features['hist_high_relevance_rate'] = (history['relevance_score'] >= 4).mean()
        
        # Domain-specific performance
        task_domain = task_info[task_info['task_id'] == exclude_task_id]['domain'].values
        if len(task_domain) > 0:
            domain_history = history_merged[history_merged['domain'] == task_domain[0]]
            features['hist_domain_assignments'] = len(domain_history)
            features['hist_domain_avg_quality'] = domain_history['quality_rating'].mean() if len(domain_history) > 0 and 'quality_rating' in domain_history.columns else 3.5
        else:
            features['hist_domain_assignments'] = 0
            features['hist_domain_avg_quality'] = 3.5
        
        return features
    
    def _empty_historical_features(self) -> Dict:
        """Return default values for empty historical features"""
        return {
            'hist_past_assignments': 0, 'hist_avg_relevance': 3.0,
            'hist_avg_quality': 3.5, 'hist_avg_hour_accuracy': 1.0,
            'hist_success_rate': 0.5, 'hist_high_relevance_rate': 0.5,
            'hist_domain_assignments': 0, 'hist_domain_avg_quality': 3.5
        }
    
    def _generate_interaction_features(self, task_assignments: pd.DataFrame,
                                       task_info: pd.DataFrame,
                                       employee_info: pd.DataFrame) -> pd.DataFrame:
        """Generate interaction features between task and employee"""
        features_list = []
        
        for _, row in task_assignments.iterrows():
            task_row = task_info[task_info['task_id'] == row['task_id']].iloc[0]
            emp_row = employee_info[employee_info['employee_id'] == row['employee_id']].iloc[0]
            
            features = {
                'interact_role_match': int(emp_row['role_level_encoded'] >= task_row['role_level_encoded']),
                'interact_role_surplus': emp_row['role_level_encoded'] - task_row['role_level_encoded'],
                'interact_can_accommodate': int(emp_row['available_hours'] >= task_row['estimated_hours']),
                'interact_workload_after': emp_row['current_workload'] + task_row['estimated_hours'],
                'interact_capacity_utilization': (emp_row['current_workload'] + task_row['estimated_hours']) / 60.0,
                'interact_domain_match': int(emp_row['department'].lower() == task_row['domain'].lower()),
                'interact_complexity_exp_ratio': task_row['complexity_score'] / (emp_row['experience_years'] + 1),
                'interact_high_priority_high_performer': int((task_row['priority_encoded'] == 3) and (emp_row['avg_rating'] >= 4.5)),
                'task_id': row['task_id'],
                'employee_id': row['employee_id']
            }
            features_list.append(features)
        
        return pd.DataFrame(features_list)
    
    def _merge_all_features(self, task_assignments: pd.DataFrame,
                           task_info: pd.DataFrame, employee_info: pd.DataFrame,
                           skill_features: pd.DataFrame, historical_features: pd.DataFrame,
                           tfidf_features: pd.DataFrame, interaction_features: pd.DataFrame) -> pd.DataFrame:
        """Merge all feature groups into final dataset"""
        
        # Start with assignments (target variable)
        final_df = task_assignments[['task_id', 'employee_id', 'relevance_score']].copy()
        
        # Task features
        task_cols = ['task_id', 'estimated_hours', 'complexity_score', 'priority_encoded',
                     'role_level_encoded', 'days_until_deadline', 'is_urgent', 
                     'complexity_per_hour'] + [col for col in task_info.columns if col.startswith('domain_')]
        if 'num_tags' in task_info.columns:
            task_cols.append('num_tags')
        final_df = final_df.merge(task_info[task_cols], on='task_id', how='left')
        
        # Employee features
        emp_cols = ['employee_id', 'experience_years', 'current_workload', 'available_hours',
                    'avg_rating', 'role_level_encoded', 'capacity_ratio', 'is_senior',
                    'is_experienced', 'high_performer'] + [col for col in employee_info.columns if col.startswith('dept_')]
        final_df = final_df.merge(employee_info[emp_cols], on='employee_id', 
                                  how='left', suffixes=('_task', '_emp'))
        
        # Skill features
        final_df = final_df.merge(skill_features, on=['task_id', 'employee_id'], how='left')
        
        # Historical features
        final_df = final_df.merge(historical_features, on=['task_id', 'employee_id'], how='left')
        
        # TF-IDF features
        final_df = final_df.merge(tfidf_features, on='task_id', how='left')
        
        # Interaction features
        final_df = final_df.merge(interaction_features, on=['task_id', 'employee_id'], how='left')
        
        # Fill missing values
        final_df = final_df.fillna(0)
        
        return final_df
    
    def save_artifacts(self, output_dir: str = 'models/artifacts') -> None:
        """Save feature engineering artifacts"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        with open(f'{output_dir}/tfidf_vectorizer.pkl', 'wb') as f:
            pickle.dump(self.tfidf_vectorizer, f)
        
        with open(f'{output_dir}/encodings.pkl', 'wb') as f:
            pickle.dump({'priority_map': self.priority_map, 'role_map': self.role_map}, f)
        
        print(f"✓ Artifacts saved to {output_dir}/")


# Example usage
if __name__ == "__main__":
    from data_loader import DataLoader
    from data_preprocessor import DataPreprocessor
    
    # Load and clean data
    loader = DataLoader()
    raw_data = loader.load_all()
    
    preprocessor = DataPreprocessor()
    cleaned_data = preprocessor.preprocess_all(raw_data)
    
    # Generate features
    engineer = FeatureEngineer()
    feature_matrix = engineer.generate_all_features(cleaned_data)
    engineer.save_artifacts()
    
    print(f"\nFinal feature matrix: {feature_matrix.shape}")
    print(f"Features: {feature_matrix.shape[1] - 3}")  # Exclude task_id, employee_id, target