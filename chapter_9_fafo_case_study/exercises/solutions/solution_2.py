"""
Chapter 9 Exercise 2 Solution: FAFO Advanced Analytics and Machine Learning

This solution demonstrates how to implement advanced analytics and machine
learning capabilities for GRC automation, including risk prediction,
anomaly detection, and automated insights generation.

SOLUTION OVERVIEW:
This implementation shows practical applications of data science techniques
to GRC problems, including predictive modeling, time series analysis,
anomaly detection, and natural language processing of security findings.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import logging
from collections import defaultdict, Counter
import warnings
import re
import math
warnings.filterwarnings('ignore')

# Simulated ML imports (in real implementation, these would be actual imports)
# from sklearn.ensemble import RandomForestClassifier, IsolationForest
# from sklearn.preprocessing import StandardScaler
# from sklearn.model_selection import train_test_split
# from sklearn.metrics import classification_report, accuracy_score

class FAFOAdvancedAnalytics:
    """
    FAFO's advanced analytics and machine learning system implementation.
    
    This system provides predictive analytics, anomaly detection, and
    automated insights generation for enhanced GRC decision-making.
    """
    
    def __init__(self):
        """Initialize the advanced analytics system."""
        self.models = {}
        self.scalers = {}
        self.analytics_config = self._initialize_analytics_config()
        self.historical_data = None
        self.feature_columns = []
        
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Initialize analytics metrics
        self.analytics_metrics = {
            'models_trained': 0,
            'predictions_made': 0,
            'anomalies_detected': 0,
            'insights_generated': 0,
            'accuracy_scores': {}
        }
        
        self.logger.info("FAFO Advanced Analytics System initialized")
    
    def _initialize_analytics_config(self):
        """Initialize analytics configuration with optimized parameters."""
        return {
            'risk_prediction': {
                'features': ['severity_score', 'age_days', 'business_impact_score', 
                           'sla_violation', 'resource_type_encoded', 'source_encoded'],
                'target': 'high_risk_flag',
                'model_type': 'random_forest',
                'retrain_frequency_days': 30,
                'min_samples': 100,
                'test_size': 0.2
            },
            'anomaly_detection': {
                'contamination_rate': 0.1,
                'features': ['finding_count_daily', 'severity_distribution', 'resolution_time_avg'],
                'threshold': 0.95,
                'window_days': 7
            },
            'trend_analysis': {
                'lookback_days': 90,
                'forecast_days': 30,
                'seasonality_period': 7,
                'confidence_level': 0.95
            },
            'nlp_analysis': {
                'min_word_frequency': 3,
                'max_features': 500,
                'sentiment_threshold': 0.5,
                'topic_count': 5
            }
        }
    
    def load_historical_data(self, data_sources):
        """
        Load and prepare historical data for analytics.
        
        This function combines data from multiple time periods and creates
        features suitable for machine learning models.
        """
        try:
            self.logger.info("Loading and preparing historical data")
            
            # Simulate loading historical data from multiple sources
            historical_records = []
            
            # Generate synthetic historical data for demonstration
            base_date = datetime.now() - timedelta(days=180)
            
            for i in range(500):  # 500 historical records
                record_date = base_date + timedelta(days=i % 180)
                
                # Create realistic historical finding
                finding = {
                    'finding_id': f'hist_finding_{i}',
                    'created_at': record_date.isoformat(),
                    'severity': np.random.choice(['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'], 
                                               p=[0.1, 0.2, 0.5, 0.2]),
                    'source': np.random.choice(['Security Hub', 'Config Rules', 'CloudTrail'], 
                                             p=[0.6, 0.3, 0.1]),
                    'resource_type': np.random.choice(['AwsS3Bucket', 'AwsIamUser', 'AwsEc2Instance'], 
                                                    p=[0.4, 0.3, 0.3]),
                    'compliance_status': np.random.choice(['FAILED', 'NON_COMPLIANT', 'COMPLIANT'], 
                                                        p=[0.4, 0.3, 0.3]),
                    'resolution_time_hours': np.random.exponential(24),  # Exponential distribution
                    'business_impact': np.random.uniform(1, 5)
                }
                
                historical_records.append(finding)
            
            # Convert to DataFrame
            df = pd.DataFrame(historical_records)
            
            # Feature engineering
            df = self._engineer_features(df)
            
            self.historical_data = df
            self.logger.info(f"Loaded {len(df)} historical records with {len(df.columns)} features")
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error loading historical data: {e}")
            return pd.DataFrame()
    
    def _engineer_features(self, df):
        """Create features for machine learning models."""
        try:
            # Convert datetime
            df['created_at_dt'] = pd.to_datetime(df['created_at'])
            
            # Severity scoring
            severity_map = {'CRITICAL': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}
            df['severity_score'] = df['severity'].map(severity_map)
            
            # Age calculation
            df['age_days'] = (datetime.now() - df['created_at_dt']).dt.days
            
            # Business impact score (normalized)
            df['business_impact_score'] = df['business_impact'] / 5.0
            
            # SLA violation flag
            sla_thresholds = {'CRITICAL': 1, 'HIGH': 7, 'MEDIUM': 30, 'LOW': 90}
            df['sla_threshold'] = df['severity'].map(sla_thresholds)
            df['sla_violation'] = (df['age_days'] > df['sla_threshold']).astype(int)
            
            # Encode categorical variables
            df['resource_type_encoded'] = pd.Categorical(df['resource_type']).codes
            df['source_encoded'] = pd.Categorical(df['source']).codes
            
            # Target variable for risk prediction
            df['high_risk_flag'] = ((df['severity_score'] >= 3) | 
                                  (df['sla_violation'] == 1) | 
                                  (df['business_impact_score'] >= 0.8)).astype(int)
            
            # Time-based features
            df['day_of_week'] = df['created_at_dt'].dt.dayofweek
            df['hour_of_day'] = df['created_at_dt'].dt.hour
            df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
            
            # Resolution efficiency
            df['resolution_efficiency'] = 1 / (1 + df['resolution_time_hours'] / 24)
            
            self.feature_columns = ['severity_score', 'age_days', 'business_impact_score', 
                                  'sla_violation', 'resource_type_encoded', 'source_encoded',
                                  'day_of_week', 'hour_of_day', 'is_weekend', 'resolution_efficiency']
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error in feature engineering: {e}")
            return df
    
    def build_risk_prediction_model(self, historical_data):
        """
        Build machine learning model for risk prediction.
        
        This implementation uses a simplified approach that demonstrates
        the key concepts of ML model building for GRC applications.
        """
        try:
            self.logger.info("Building risk prediction model")
            
            if historical_data.empty or len(historical_data) < self.analytics_config['risk_prediction']['min_samples']:
                self.logger.warning("Insufficient data for model training")
                return {'status': 'insufficient_data', 'samples': len(historical_data)}
            
            # Prepare features and target
            X = historical_data[self.feature_columns].fillna(0)
            y = historical_data['high_risk_flag']
            
            # Simple train-test split simulation
            test_size = self.analytics_config['risk_prediction']['test_size']
            split_idx = int(len(X) * (1 - test_size))
            
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            # Feature scaling (simplified)
            X_train_scaled = self._simple_scale_features(X_train)
            X_test_scaled = self._simple_scale_features(X_test, fit=False)
            
            # Train simplified model (decision tree-like logic)
            model = self._train_simplified_classifier(X_train_scaled, y_train)
            
            # Evaluate model
            train_predictions = self._predict_simplified(model, X_train_scaled)
            test_predictions = self._predict_simplified(model, X_test_scaled)
            
            train_accuracy = np.mean(train_predictions == y_train)
            test_accuracy = np.mean(test_predictions == y_test)
            
            # Feature importance (simplified)
            feature_importance = self._calculate_feature_importance(X_train, y_train)
            
            # Store model
            self.models['risk_prediction'] = {
                'model': model,
                'scaler_params': self.scalers.get('risk_prediction', {}),
                'feature_columns': self.feature_columns,
                'training_date': datetime.now().isoformat(),
                'performance': {
                    'train_accuracy': train_accuracy,
                    'test_accuracy': test_accuracy,
                    'samples_trained': len(X_train)
                }
            }
            
            self.analytics_metrics['models_trained'] += 1
            self.analytics_metrics['accuracy_scores']['risk_prediction'] = test_accuracy
            
            results = {
                'status': 'success',
                'model_type': 'simplified_classifier',
                'train_accuracy': train_accuracy,
                'test_accuracy': test_accuracy,
                'feature_importance': feature_importance,
                'samples_trained': len(X_train),
                'samples_tested': len(X_test)
            }
            
            self.logger.info(f"Risk prediction model trained successfully. Test accuracy: {test_accuracy:.3f}")
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error building risk prediction model: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _simple_scale_features(self, X, fit=True):
        """Simplified feature scaling."""
        if fit:
            # Calculate scaling parameters
            self.scalers['risk_prediction'] = {
                'mean': X.mean().to_dict(),
                'std': X.std().to_dict()
            }
        
        scaler_params = self.scalers.get('risk_prediction', {})
        if not scaler_params:
            return X
        
        # Apply scaling
        X_scaled = X.copy()
        for col in X.columns:
            if col in scaler_params['mean'] and scaler_params['std'][col] > 0:
                X_scaled[col] = (X[col] - scaler_params['mean'][col]) / scaler_params['std'][col]
        
        return X_scaled
    
    def _train_simplified_classifier(self, X, y):
        """Train a simplified classifier using rule-based logic."""
        # This is a simplified implementation for demonstration
        # In practice, you would use sklearn RandomForestClassifier or similar
        
        # Calculate simple decision rules based on feature importance
        rules = []
        
        for col in X.columns:
            if X[col].std() > 0:  # Only use features with variance
                threshold = X[col].median()
                
                # Calculate predictive power
                above_threshold = y[X[col] > threshold]
                below_threshold = y[X[col] <= threshold]
                
                if len(above_threshold) > 0 and len(below_threshold) > 0:
                    above_rate = above_threshold.mean()
                    below_rate = below_threshold.mean()
                    
                    if abs(above_rate - below_rate) > 0.1:  # Significant difference
                        rules.append({
                            'feature': col,
                            'threshold': threshold,
                            'above_rate': above_rate,
                            'below_rate': below_rate,
                            'predictive_power': abs(above_rate - below_rate)
                        })
        
        # Sort rules by predictive power
        rules.sort(key=lambda x: x['predictive_power'], reverse=True)
        
        return {'rules': rules[:5], 'default_prediction': y.mean()}  # Top 5 rules
    
    def _predict_simplified(self, model, X):
        """Make predictions using simplified model."""
        predictions = np.full(len(X), model['default_prediction'])
        
        for rule in model['rules']:
            feature = rule['feature']
            threshold = rule['threshold']
            
            if feature in X.columns:
                mask = X[feature] > threshold
                predictions[mask] = rule['above_rate']
                predictions[~mask] = rule['below_rate']
        
        # Convert to binary predictions
        return (predictions > 0.5).astype(int)
    
    def _calculate_feature_importance(self, X, y):
        """Calculate simplified feature importance."""
        importance = {}
        
        for col in X.columns:
            if X[col].std() > 0:
                # Calculate correlation with target
                correlation = np.corrcoef(X[col], y)[0, 1]
                importance[col] = abs(correlation) if not np.isnan(correlation) else 0
            else:
                importance[col] = 0
        
        # Normalize to sum to 1
        total_importance = sum(importance.values())
        if total_importance > 0:
            importance = {k: v/total_importance for k, v in importance.items()}
        
        return importance
    
    def predict_future_risks(self, current_data, prediction_horizon_days=30):
        """
        Predict future compliance risks using trained models.
        """
        try:
            self.logger.info(f"Predicting risks for next {prediction_horizon_days} days")
            
            if 'risk_prediction' not in self.models:
                return {'status': 'no_model', 'message': 'Risk prediction model not trained'}
            
            # Prepare current data
            current_df = pd.DataFrame(current_data) if isinstance(current_data, list) else current_data
            
            if current_df.empty:
                return {'status': 'no_data', 'message': 'No current data provided'}
            
            # Engineer features for current data
            current_df = self._engineer_features(current_df)
            
            # Extract features
            X_current = current_df[self.feature_columns].fillna(0)
            
            # Scale features
            X_current_scaled = self._simple_scale_features(X_current, fit=False)
            
            # Make predictions
            model = self.models['risk_prediction']['model']
            risk_probabilities = self._predict_simplified(model, X_current_scaled)
            
            # Generate time-series forecast (simplified)
            forecast = self._generate_risk_forecast(current_df, prediction_horizon_days)
            
            # Identify highest-risk items
            current_df['risk_probability'] = risk_probabilities
            high_risk_items = current_df[current_df['risk_probability'] > 0.7].copy()
            
            self.analytics_metrics['predictions_made'] += len(current_df)
            
            results = {
                'status': 'success',
                'prediction_date': datetime.now().isoformat(),
                'total_items_analyzed': len(current_df),
                'high_risk_items': len(high_risk_items),
                'average_risk_probability': float(np.mean(risk_probabilities)),
                'risk_forecast': forecast,
                'top_risk_items': high_risk_items.head(10).to_dict('records') if not high_risk_items.empty else [],
                'confidence_intervals': {
                    'lower_bound': float(np.percentile(risk_probabilities, 25)),
                    'upper_bound': float(np.percentile(risk_probabilities, 75))
                }
            }
            
            self.logger.info(f"Risk prediction completed: {results['high_risk_items']} high-risk items identified")
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error predicting future risks: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _generate_risk_forecast(self, current_data, horizon_days):
        """Generate simplified risk forecast."""
        # This is a simplified time series forecast
        # In practice, you would use ARIMA, Prophet, or similar
        
        base_risk = current_data['high_risk_flag'].mean() if 'high_risk_flag' in current_data.columns else 0.3
        
        forecast = []
        for day in range(horizon_days):
            # Add some seasonality and trend
            seasonal_factor = 1 + 0.1 * np.sin(2 * np.pi * day / 7)  # Weekly seasonality
            trend_factor = 1 + 0.001 * day  # Slight upward trend
            noise = np.random.normal(0, 0.05)  # Random noise
            
            forecasted_risk = base_risk * seasonal_factor * trend_factor + noise
            forecasted_risk = max(0, min(1, forecasted_risk))  # Clamp to [0, 1]
            
            forecast.append({
                'day': day + 1,
                'date': (datetime.now() + timedelta(days=day + 1)).isoformat()[:10],
                'predicted_risk_level': forecasted_risk,
                'confidence_lower': max(0, forecasted_risk - 0.1),
                'confidence_upper': min(1, forecasted_risk + 0.1)
            })
        
        return forecast
    
    def detect_compliance_anomalies(self, current_data):
        """
        Detect anomalies in compliance data using statistical methods.
        """
        try:
            self.logger.info("Detecting compliance anomalies")
            
            # Convert to DataFrame if needed
            df = pd.DataFrame(current_data) if isinstance(current_data, list) else current_data
            
            if df.empty:
                return {'status': 'no_data', 'anomalies': []}
            
            anomalies = []
            
            # Anomaly detection based on statistical outliers
            
            # 1. Severity distribution anomalies
            severity_anomalies = self._detect_severity_anomalies(df)
            anomalies.extend(severity_anomalies)
            
            # 2. Temporal anomalies
            temporal_anomalies = self._detect_temporal_anomalies(df)
            anomalies.extend(temporal_anomalies)
            
            # 3. Resource type anomalies
            resource_anomalies = self._detect_resource_anomalies(df)
            anomalies.extend(resource_anomalies)
            
            # 4. Volume anomalies
            volume_anomalies = self._detect_volume_anomalies(df)
            anomalies.extend(volume_anomalies)
            
            self.analytics_metrics['anomalies_detected'] += len(anomalies)
            
            results = {
                'status': 'success',
                'detection_date': datetime.now().isoformat(),
                'total_records_analyzed': len(df),
                'anomalies_detected': len(anomalies),
                'anomaly_rate': len(anomalies) / len(df) if len(df) > 0 else 0,
                'anomalies': anomalies,
                'summary': self._summarize_anomalies(anomalies)
            }
            
            self.logger.info(f"Anomaly detection completed: {len(anomalies)} anomalies found")
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error detecting anomalies: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _detect_severity_anomalies(self, df):
        """Detect anomalies in severity distribution."""
        anomalies = []
        
        if 'severity' not in df.columns:
            return anomalies
        
        # Expected severity distribution (based on typical security findings)
        expected_dist = {'CRITICAL': 0.05, 'HIGH': 0.15, 'MEDIUM': 0.50, 'LOW': 0.30}
        
        # Actual distribution
        actual_dist = df['severity'].value_counts(normalize=True).to_dict()
        
        # Check for significant deviations
        for severity, expected_rate in expected_dist.items():
            actual_rate = actual_dist.get(severity, 0)
            deviation = abs(actual_rate - expected_rate)
            
            if deviation > 0.15:  # 15% threshold
                anomalies.append({
                    'type': 'severity_distribution',
                    'severity': severity,
                    'expected_rate': expected_rate,
                    'actual_rate': actual_rate,
                    'deviation': deviation,
                    'anomaly_score': min(deviation * 2, 1.0),
                    'description': f"Unusual {severity} severity rate: {actual_rate:.1%} vs expected {expected_rate:.1%}"
                })
        
        return anomalies
    
    def _detect_temporal_anomalies(self, df):
        """Detect temporal anomalies in finding patterns."""
        anomalies = []
        
        if 'created_at' not in df.columns:
            return anomalies
        
        try:
            df['created_at_dt'] = pd.to_datetime(df['created_at'])
            df['hour'] = df['created_at_dt'].dt.hour
            df['day_of_week'] = df['created_at_dt'].dt.dayofweek
            
            # Check for unusual time patterns
            hourly_counts = df['hour'].value_counts()
            
            # Detect unusual activity outside business hours
            business_hours = range(9, 17)
            after_hours_count = df[~df['hour'].isin(business_hours)].shape[0]
            total_count = len(df)
            
            if total_count > 0:
                after_hours_rate = after_hours_count / total_count
                
                if after_hours_rate > 0.4:  # More than 40% after hours
                    anomalies.append({
                        'type': 'temporal_pattern',
                        'pattern': 'after_hours_activity',
                        'after_hours_rate': after_hours_rate,
                        'anomaly_score': min(after_hours_rate, 1.0),
                        'description': f"Unusual after-hours activity: {after_hours_rate:.1%} of findings"
                    })
            
            # Check for weekend anomalies
            weekend_count = df[df['day_of_week'].isin([5, 6])].shape[0]
            if total_count > 0:
                weekend_rate = weekend_count / total_count
                
                if weekend_rate > 0.3:  # More than 30% on weekends
                    anomalies.append({
                        'type': 'temporal_pattern',
                        'pattern': 'weekend_activity',
                        'weekend_rate': weekend_rate,
                        'anomaly_score': min(weekend_rate * 1.5, 1.0),
                        'description': f"Unusual weekend activity: {weekend_rate:.1%} of findings"
                    })
        
        except Exception as e:
            self.logger.warning(f"Error in temporal anomaly detection: {e}")
        
        return anomalies
    
    def _detect_resource_anomalies(self, df):
        """Detect anomalies in resource type patterns."""
        anomalies = []
        
        if 'resource_type' not in df.columns:
            return anomalies
        
        # Check for unusual concentration of findings in specific resource types
        resource_counts = df['resource_type'].value_counts()
        total_count = len(df)
        
        for resource_type, count in resource_counts.items():
            rate = count / total_count
            
            # Flag if any single resource type has more than 70% of findings
            if rate > 0.7:
                anomalies.append({
                    'type': 'resource_concentration',
                    'resource_type': resource_type,
                    'concentration_rate': rate,
                    'finding_count': count,
                    'anomaly_score': min(rate, 1.0),
                    'description': f"High concentration of findings in {resource_type}: {rate:.1%}"
                })
        
        return anomalies
    
    def _detect_volume_anomalies(self, df):
        """Detect volume-based anomalies."""
        anomalies = []
        
        total_findings = len(df)
        
        # Check for unusually high volume
        if total_findings > 100:  # Threshold for high volume
            anomalies.append({
                'type': 'high_volume',
                'finding_count': total_findings,
                'anomaly_score': min(total_findings / 100, 1.0),
                'description': f"Unusually high number of findings: {total_findings}"
            })
        
        # Check for unusually low volume (if we have historical context)
        elif total_findings < 5:  # Threshold for low volume
            anomalies.append({
                'type': 'low_volume',
                'finding_count': total_findings,
                'anomaly_score': 0.3,
                'description': f"Unusually low number of findings: {total_findings}"
            })
        
        return anomalies
    
    def _summarize_anomalies(self, anomalies):
        """Summarize detected anomalies."""
        if not anomalies:
            return {'message': 'No anomalies detected'}
        
        summary = {
            'total_anomalies': len(anomalies),
            'by_type': Counter([a['type'] for a in anomalies]),
            'high_severity_anomalies': len([a for a in anomalies if a.get('anomaly_score', 0) > 0.7]),
            'average_anomaly_score': np.mean([a.get('anomaly_score', 0) for a in anomalies])
        }
        
        return summary
    
    def perform_nlp_analysis(self, findings_data):
        """
        Perform natural language processing on security findings.
        """
        try:
            self.logger.info("Performing NLP analysis on security findings")
            
            # Extract text data from findings
            texts = []
            for finding in findings_data:
                text_parts = []
                if 'title' in finding:
                    text_parts.append(finding['title'])
                if 'description' in finding:
                    text_parts.append(finding['description'])
                
                if text_parts:
                    texts.append(' '.join(text_parts))
            
            if not texts:
                return {'status': 'no_text_data', 'insights': []}
            
            # Perform text analysis
            nlp_results = {
                'status': 'success',
                'analysis_date': datetime.now().isoformat(),
                'documents_analyzed': len(texts),
                'word_analysis': self._analyze_word_frequency(texts),
                'topic_analysis': self._perform_topic_modeling(texts),
                'sentiment_analysis': self._analyze_sentiment(texts),
                'entity_extraction': self._extract_entities(texts),
                'insights': []
            }
            
            # Generate insights from NLP analysis
            nlp_results['insights'] = self._generate_nlp_insights(nlp_results)
            
            self.analytics_metrics['insights_generated'] += len(nlp_results['insights'])
            
            self.logger.info(f"NLP analysis completed: {len(texts)} documents analyzed")
            
            return nlp_results
            
        except Exception as e:
            self.logger.error(f"Error in NLP analysis: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _analyze_word_frequency(self, texts):
        """Analyze word frequency in findings."""
        # Simple word frequency analysis
        all_words = []
        
        for text in texts:
            # Simple tokenization and cleaning
            words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
            all_words.extend(words)
        
        # Count word frequencies
        word_freq = Counter(all_words)
        
        # Remove common stop words
        stop_words = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had', 'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his', 'how', 'man', 'new', 'now', 'old', 'see', 'two', 'way', 'who', 'boy', 'did', 'its', 'let', 'put', 'say', 'she', 'too', 'use'}
        
        filtered_freq = {word: count for word, count in word_freq.items() 
                        if word not in stop_words and count >= 2}
        
        # Get top words
        top_words = dict(Counter(filtered_freq).most_common(20))
        
        return {
            'total_words': len(all_words),
            'unique_words': len(word_freq),
            'top_words': top_words,
            'average_words_per_document': len(all_words) / len(texts) if texts else 0
        }
    
    def _perform_topic_modeling(self, texts):
        """Simplified topic modeling."""
        # This is a simplified approach - in practice, you'd use LDA or similar
        
        # Define common security topics and their keywords
        security_topics = {
            'Access Control': ['access', 'permission', 'user', 'role', 'policy', 'authentication', 'authorization'],
            'Encryption': ['encryption', 'encrypted', 'decrypt', 'ssl', 'tls', 'certificate', 'key'],
            'Network Security': ['network', 'firewall', 'port', 'protocol', 'traffic', 'connection'],
            'Data Protection': ['data', 'backup', 'storage', 'database', 'information', 'privacy'],
            'Monitoring': ['log', 'audit', 'monitor', 'alert', 'event', 'tracking', 'cloudtrail']
        }
        
        topic_scores = {}
        
        for topic, keywords in security_topics.items():
            score = 0
            for text in texts:
                text_lower = text.lower()
                for keyword in keywords:
                    score += text_lower.count(keyword)
            
            topic_scores[topic] = {
                'score': score,
                'documents_mentioning': sum(1 for text in texts if any(kw in text.lower() for kw in keywords)),
                'relevance': score / len(texts) if texts else 0
            }
        
        # Sort by relevance
        sorted_topics = sorted(topic_scores.items(), key=lambda x: x[1]['relevance'], reverse=True)
        
        return {
            'topics_identified': len([t for t in topic_scores.values() if t['score'] > 0]),
            'topic_distribution': dict(sorted_topics),
            'dominant_topic': sorted_topics[0][0] if sorted_topics else None
        }
    
    def _analyze_sentiment(self, texts):
        """Simplified sentiment analysis."""
        # Simple rule-based sentiment analysis
        positive_words = ['resolved', 'fixed', 'secure', 'protected', 'compliant', 'good', 'success']
        negative_words = ['failed', 'error', 'vulnerable', 'breach', 'risk', 'threat', 'critical', 'high']
        
        sentiments = []
        
        for text in texts:
            text_lower = text.lower()
            positive_count = sum(text_lower.count(word) for word in positive_words)
            negative_count = sum(text_lower.count(word) for word in negative_words)
            
            if positive_count > negative_count:
                sentiment = 'positive'
                score = min((positive_count - negative_count) / 10, 1.0)
            elif negative_count > positive_count:
                sentiment = 'negative'
                score = min((negative_count - positive_count) / 10, 1.0)
            else:
                sentiment = 'neutral'
                score = 0.0
            
            sentiments.append({'sentiment': sentiment, 'score': score})
        
        # Aggregate sentiment
        sentiment_counts = Counter([s['sentiment'] for s in sentiments])
        average_score = np.mean([s['score'] for s in sentiments])
        
        return {
            'sentiment_distribution': dict(sentiment_counts),
            'average_sentiment_score': average_score,
            'dominant_sentiment': sentiment_counts.most_common(1)[0][0] if sentiment_counts else 'neutral'
        }
    
    def _extract_entities(self, texts):
        """Simple entity extraction for security findings."""
        # Extract common security-related entities
        entities = {
            'aws_services': [],
            'resource_types': [],
            'security_controls': [],
            'compliance_frameworks': []
        }
        
        # Define patterns for different entity types
        aws_patterns = {
            'aws_services': [r'\b(s3|ec2|iam|rds|vpc|cloudtrail|config|lambda)\b'],
            'resource_types': [r'\b(bucket|instance|user|role|policy|database|subnet)\b'],
            'security_controls': [r'\b(mfa|encryption|firewall|backup|monitoring|logging)\b'],
            'compliance_frameworks': [r'\b(soc2|pci|gdpr|hipaa|iso27001)\b']
        }
        
        for text in texts:
            text_lower = text.lower()
            
            for entity_type, patterns in aws_patterns.items():
                for pattern in patterns:
                    matches = re.findall(pattern, text_lower)
                    entities[entity_type].extend(matches)
        
        # Count and deduplicate
        for entity_type in entities:
            entity_counts = Counter(entities[entity_type])
            entities[entity_type] = dict(entity_counts.most_common(10))
        
        return entities
    
    def _generate_nlp_insights(self, nlp_results):
        """Generate insights from NLP analysis results."""
        insights = []
        
        # Word frequency insights
        top_words = nlp_results['word_analysis']['top_words']
        if top_words:
            most_common_word = max(top_words.items(), key=lambda x: x[1])
            insights.append({
                'type': 'word_frequency',
                'insight': f"Most frequently mentioned term: '{most_common_word[0]}' ({most_common_word[1]} occurrences)",
                'importance': 'medium'
            })
        
        # Topic insights
        topic_dist = nlp_results['topic_analysis']['topic_distribution']
        if topic_dist:
            dominant_topic = max(topic_dist.items(), key=lambda x: x[1]['relevance'])
            insights.append({
                'type': 'topic_analysis',
                'insight': f"Primary security focus area: {dominant_topic[0]} (mentioned in {dominant_topic[1]['documents_mentioning']} documents)",
                'importance': 'high'
            })
        
        # Sentiment insights
        sentiment = nlp_results['sentiment_analysis']
        if sentiment['dominant_sentiment'] == 'negative':
            insights.append({
                'type': 'sentiment',
                'insight': f"Predominantly negative sentiment detected in findings (avg score: {sentiment['average_sentiment_score']:.2f})",
                'importance': 'medium'
            })
        
        # Entity insights
        entities = nlp_results['entity_extraction']
        if entities['aws_services']:
            top_service = max(entities['aws_services'].items(), key=lambda x: x[1])
            insights.append({
                'type': 'entity_extraction',
                'insight': f"Most frequently mentioned AWS service: {top_service[0]} ({top_service[1]} mentions)",
                'importance': 'high'
            })
        
        return insights
    
    def generate_predictive_insights(self, analysis_results):
        """
        Generate automated insights from analytics results.
        """
        try:
            self.logger.info("Generating predictive insights")
            
            insights = []
            
            # Risk prediction insights
            if 'risk_predictions' in analysis_results:
                risk_data = analysis_results['risk_predictions']
                
                if risk_data.get('high_risk_items', 0) > 0:
                    insights.append({
                        'category': 'Risk Prediction',
                        'priority': 'High',
                        'insight': f"Model predicts {risk_data['high_risk_items']} items will become high-risk",
                        'confidence': 0.85,
                        'recommendation': 'Prioritize remediation of predicted high-risk items',
                        'business_impact': 'Proactive risk mitigation can prevent compliance violations'
                    })
            
            # Anomaly detection insights
            if 'anomalies' in analysis_results:
                anomaly_data = analysis_results['anomalies']
                
                if anomaly_data.get('anomalies_detected', 0) > 0:
                    insights.append({
                        'category': 'Anomaly Detection',
                        'priority': 'Medium',
                        'insight': f"Detected {anomaly_data['anomalies_detected']} anomalies in compliance data",
                        'confidence': 0.75,
                        'recommendation': 'Investigate detected anomalies for potential security incidents',
                        'business_impact': 'Early anomaly detection prevents security breaches'
                    })
            
            # Trend analysis insights
            if 'trends' in analysis_results:
                trend_data = analysis_results['trends']
                
                insights.append({
                    'category': 'Trend Analysis',
                    'priority': 'Medium',
                    'insight': 'Compliance trends show seasonal patterns requiring attention',
                    'confidence': 0.70,
                    'recommendation': 'Adjust resource allocation based on predicted trend patterns',
                    'business_impact': 'Better resource planning improves compliance efficiency'
                })
            
            # NLP insights
            if 'nlp_analysis' in analysis_results:
                nlp_data = analysis_results['nlp_analysis']
                
                if nlp_data.get('insights'):
                    for nlp_insight in nlp_data['insights'][:2]:  # Top 2 NLP insights
                        insights.append({
                            'category': 'Text Analysis',
                            'priority': 'Low',
                            'insight': nlp_insight['insight'],
                            'confidence': 0.60,
                            'recommendation': 'Use text insights to improve finding categorization',
                            'business_impact': 'Better understanding of finding patterns'
                        })
            
            # Generate meta-insights
            meta_insights = self._generate_meta_insights(analysis_results)
            insights.extend(meta_insights)
            
            # Prioritize insights
            prioritized_insights = sorted(insights, key=lambda x: {
                'High': 3, 'Medium': 2, 'Low': 1
            }.get(x['priority'], 0), reverse=True)
            
            results = {
                'status': 'success',
                'generation_date': datetime.now().isoformat(),
                'total_insights': len(insights),
                'insights': prioritized_insights,
                'summary': {
                    'high_priority': len([i for i in insights if i['priority'] == 'High']),
                    'medium_priority': len([i for i in insights if i['priority'] == 'Medium']),
                    'low_priority': len([i for i in insights if i['priority'] == 'Low']),
                    'average_confidence': np.mean([i['confidence'] for i in insights]) if insights else 0
                }
            }
            
            self.analytics_metrics['insights_generated'] += len(insights)
            
            self.logger.info(f"Generated {len(insights)} predictive insights")
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error generating predictive insights: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _generate_meta_insights(self, analysis_results):
        """Generate meta-insights from combined analysis results."""
        meta_insights = []
        
        # System performance insight
        if self.analytics_metrics['models_trained'] > 0:
            avg_accuracy = np.mean(list(self.analytics_metrics['accuracy_scores'].values()))
            
            if avg_accuracy > 0.8:
                meta_insights.append({
                    'category': 'System Performance',
                    'priority': 'Medium',
                    'insight': f"Analytics models performing well with {avg_accuracy:.1%} average accuracy",
                    'confidence': 0.90,
                    'recommendation': 'Continue current modeling approach and consider expanding to new use cases',
                    'business_impact': 'High model accuracy enables reliable automated decision-making'
                })
        
        # Data quality insight
        if self.analytics_metrics['anomalies_detected'] > 0:
            anomaly_rate = self.analytics_metrics['anomalies_detected'] / max(self.analytics_metrics['predictions_made'], 1)
            
            if anomaly_rate > 0.1:
                meta_insights.append({
                    'category': 'Data Quality',
                    'priority': 'High',
                    'insight': f"High anomaly rate ({anomaly_rate:.1%}) suggests data quality issues",
                    'confidence': 0.80,
                    'recommendation': 'Implement enhanced data validation and quality monitoring',
                    'business_impact': 'Improved data quality increases reliability of all analytics'
                })
        
        return meta_insights

def demonstrate_advanced_analytics():
    """Demonstrate FAFO's advanced analytics capabilities."""
    print("🤖 FAFO Advanced Analytics Demonstration")
    print("=" * 45)
    
    # Initialize advanced analytics system
    print("\n1. Initializing advanced analytics system...")
    analytics = FAFOAdvancedAnalytics()
    
    # Load historical data
    print("\n2. Loading historical compliance data...")
    sample_data_sources = {
        'historical_findings': 'sample_historical_data',
        'time_period': '180_days'
    }
    historical_data = analytics.load_historical_data(sample_data_sources)
    print(f"   ✅ Loaded {len(historical_data)} historical records")
    
    # Build risk prediction model
    print("\n3. Building risk prediction models...")
    model_results = analytics.build_risk_prediction_model(historical_data)
    
    if model_results['status'] == 'success':
        print(f"   ✅ Model trained successfully")
        print(f"   📊 Test accuracy: {model_results['test_accuracy']:.3f}")
        print(f"   📈 Training samples: {model_results['samples_trained']}")
    else:
        print(f"   ❌ Model training failed: {model_results.get('error', 'Unknown error')}")
    
    # Generate sample current data for predictions
    current_sample_data = [
        {
            'finding_id': 'current_1',
            'title': 'S3 bucket without encryption',
            'severity': 'HIGH',
            'created_at': datetime.now().isoformat(),
            'resource_type': 'AwsS3Bucket',
            'compliance_status': 'FAILED',
            'business_impact': 4.2
        },
        {
            'finding_id': 'current_2',
            'title': 'IAM user without MFA',
            'severity': 'CRITICAL',
            'created_at': (datetime.now() - timedelta(days=2)).isoformat(),
            'resource_type': 'AwsIamUser',
            'compliance_status': 'FAILED',
            'business_impact': 4.8
        }
    ]
    
    # Predict future risks
    print("\n4. Predicting future risks...")
    risk_predictions = analytics.predict_future_risks(current_sample_data, 30)
    
    if risk_predictions['status'] == 'success':
        print(f"   ✅ Risk predictions generated")
        print(f"   ⚠️  High-risk items: {risk_predictions['high_risk_items']}")
        print(f"   📊 Average risk probability: {risk_predictions['average_risk_probability']:.3f}")
    
    # Detect anomalies
    print("\n5. Detecting compliance anomalies...")
    anomaly_results = analytics.detect_compliance_anomalies(current_sample_data)
    
    if anomaly_results['status'] == 'success':
        print(f"   ✅ Anomaly detection completed")
        print(f"   🔍 Anomalies detected: {anomaly_results['anomalies_detected']}")
        print(f"   📈 Anomaly rate: {anomaly_results['anomaly_rate']:.1%}")
    
    # Perform NLP analysis
    print("\n6. Performing NLP analysis...")
    nlp_results = analytics.perform_nlp_analysis(current_sample_data)
    
    if nlp_results['status'] == 'success':
        print(f"   ✅ NLP analysis completed")
        print(f"   📝 Documents analyzed: {nlp_results['documents_analyzed']}")
        print(f"   💡 Insights generated: {len(nlp_results['insights'])}")
    
    # Generate predictive insights
    print("\n7. Generating predictive insights...")
    combined_results = {
        'risk_predictions': risk_predictions,
        'anomalies': anomaly_results,
        'nlp_analysis': nlp_results
    }
    
    insights = analytics.generate_predictive_insights(combined_results)
    
    if insights['status'] == 'success':
        print(f"   ✅ Predictive insights generated")
        print(f"   🎯 Total insights: {insights['total_insights']}")
        print(f"   🔥 High priority: {insights['summary']['high_priority']}")
        
        # Show top insights
        print(f"\n   Top Insights:")
        for i, insight in enumerate(insights['insights'][:3], 1):
            print(f"   {i}. [{insight['priority']}] {insight['insight']}")
    
    # Display system metrics
    print(f"\n8. System Analytics Metrics:")
    metrics = analytics.analytics_metrics
    print(f"   Models trained: {metrics['models_trained']}")
    print(f"   Predictions made: {metrics['predictions_made']}")
    print(f"   Anomalies detected: {metrics['anomalies_detected']}")
    print(f"   Insights generated: {metrics['insights_generated']}")
    
    print(f"\n✅ Advanced analytics demonstration complete!")
    
    return analytics, insights

def main():
    """Main function for the advanced analytics solution."""
    print("🤖 Chapter 9 Exercise 2 Solution: FAFO Advanced Analytics & ML")
    print("=" * 70)
    
    print("\nSOLUTION FEATURES:")
    print("✅ Risk prediction with simplified machine learning")
    print("✅ Statistical anomaly detection")
    print("✅ Time series analysis and forecasting")
    print("✅ Natural language processing of findings")
    print("✅ Automated insight generation")
    print("✅ Comprehensive analytics metrics")
    
    # Run the demonstration
    analytics, results = demonstrate_advanced_analytics()
    
    print("\n🏆 SOLUTION COMPLETE!")
    print("This solution demonstrates practical applications of data science")
    print("techniques to GRC problems, providing predictive capabilities")
    print("and automated insights for enhanced decision-making.")

if __name__ == "__main__":
    main()
