"""
Customer Health Scoring Model - Portfolio Project
=================================================

A comprehensive customer health scoring system that predicts churn risk
and identifies growth opportunities using machine learning.

Author: Mattia Magi
Purpose: Portfolio demonstration for Meltwater GTM Analytics position
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, roc_auc_score, mean_absolute_error
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class CustomerHealthScoring:
    """
    Advanced customer health scoring system that combines multiple data sources
    to predict customer churn risk and identify expansion opportunities.
    """
    
    def __init__(self):
        self.churn_model = None
        self.expansion_model = None
        self.scaler = StandardScaler()
        self.feature_importance = {}
        self.health_scores = {}
        
    def generate_sample_data(self, n_customers=1000):
        """
        Generate realistic customer data for demonstration
        """
        np.random.seed(42)
        
        # Customer demographics and firmographics
        customers = pd.DataFrame({
            'customer_id': range(1, n_customers + 1),
            'company_size': np.random.choice(['SMB', 'Mid-Market', 'Enterprise'], 
                                           n_customers, p=[0.5, 0.3, 0.2]),
            'industry': np.random.choice(['Technology', 'Healthcare', 'Finance', 'Retail', 'Other'], 
                                       n_customers, p=[0.3, 0.2, 0.2, 0.15, 0.15]),
            'contract_value': np.random.lognormal(mean=9, sigma=0.8, size=n_customers),
            'contract_length': np.random.choice([12, 24, 36], n_customers, p=[0.6, 0.3, 0.1]),
            'days_since_onboarding': np.random.randint(30, 1095, n_customers)
        })
        
        # Usage and engagement metrics
        customers['monthly_logins'] = np.random.poisson(lam=15, size=n_customers)
        customers['features_used'] = np.random.randint(1, 20, n_customers)
        customers['support_tickets'] = np.random.poisson(lam=2, size=n_customers)
        customers['training_sessions_attended'] = np.random.poisson(lam=1, size=n_customers)
        customers['api_calls_monthly'] = np.random.exponential(scale=1000, size=n_customers)
        
        # Financial and relationship metrics
        customers['payment_delays'] = np.random.poisson(lam=0.5, size=n_customers)
        customers['nps_score'] = np.random.normal(loc=7, scale=2, size=n_customers).clip(0, 10)
        customers['executive_engagement'] = np.random.choice([0, 1], n_customers, p=[0.7, 0.3])
        customers['renewal_history'] = np.random.choice([0, 1, 2, 3], n_customers, p=[0.1, 0.2, 0.4, 0.3])
        
        # Target variables (simulate realistic relationships)
        # Churn probability influenced by multiple factors
        churn_prob = (
            0.3 * (customers['monthly_logins'] < 5) +
            0.2 * (customers['nps_score'] < 5) +
            0.2 * (customers['support_tickets'] > 5) +
            0.15 * (customers['payment_delays'] > 2) +
            0.1 * (customers['features_used'] < 3) +
            0.05 * np.random.random(n_customers)
        ).clip(0, 1)
        
        customers['churned'] = np.random.binomial(1, churn_prob)
        
        # Expansion revenue potential
        customers['expansion_revenue'] = np.where(
            customers['churned'] == 0,
            np.maximum(0, customers['contract_value'] * 
                      np.random.normal(0.2, 0.15, n_customers) *
                      (customers['nps_score'] / 10) *
                      (customers['features_used'] / 20)),
            0
        )
        
        return customers
    
    def engineer_features(self, df):
        """
        Create advanced features for model training
        """
        features = df.copy()
        
        # Engagement score
        features['engagement_score'] = (
            features['monthly_logins'] * 0.3 +
            features['features_used'] * 0.4 +
            features['api_calls_monthly'] / 100 * 0.3
        )
        
        # Risk indicators
        features['risk_indicators'] = (
            features['support_tickets'] +
            features['payment_delays'] * 2 +
            (features['nps_score'] < 6).astype(int) * 3
        )
        
        # Customer maturity
        features['customer_maturity'] = np.select([
            features['days_since_onboarding'] < 90,
            features['days_since_onboarding'] < 365,
            features['days_since_onboarding'] >= 365
        ], ['New', 'Growing', 'Mature'], default='Unknown')
        
        # Value segment
        features['value_segment'] = pd.qcut(features['contract_value'], 
                                          q=4, labels=['Low', 'Medium', 'High', 'Premium'])
        
        # Encode categorical variables
        le = LabelEncoder()
        categorical_cols = ['company_size', 'industry', 'customer_maturity', 'value_segment']
        for col in categorical_cols:
            features[f'{col}_encoded'] = le.fit_transform(features[col])
        
        return features
    
    def train_churn_model(self, df):
        """
        Train machine learning model to predict churn risk
        """
        # Prepare features
        feature_cols = [
            'contract_value', 'contract_length', 'days_since_onboarding',
            'monthly_logins', 'features_used', 'support_tickets',
            'training_sessions_attended', 'api_calls_monthly', 'payment_delays',
            'nps_score', 'executive_engagement', 'renewal_history',
            'engagement_score', 'risk_indicators',
            'company_size_encoded', 'industry_encoded', 
            'customer_maturity_encoded', 'value_segment_encoded'
        ]
        
        X = df[feature_cols]
        y = df['churned']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.churn_model = RandomForestClassifier(
            n_estimators=100, random_state=42, class_weight='balanced'
        )
        self.churn_model.fit(X_train_scaled, y_train)
        
        # Evaluate model
        y_pred = self.churn_model.predict(X_test_scaled)
        y_pred_proba = self.churn_model.predict_proba(X_test_scaled)[:, 1]
        
        print("Churn Model Performance:")
        print(f"ROC-AUC Score: {roc_auc_score(y_test, y_pred_proba):.3f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        # Feature importance
        self.feature_importance['churn'] = dict(zip(
            feature_cols, self.churn_model.feature_importances_
        ))
        
        return X_test_scaled, y_test, y_pred_proba
    
    def train_expansion_model(self, df):
        """
        Train model to predict expansion revenue opportunity
        """
        # Only use non-churned customers
        active_customers = df[df['churned'] == 0].copy()
        
        feature_cols = [
            'contract_value', 'contract_length', 'days_since_onboarding',
            'monthly_logins', 'features_used', 'support_tickets',
            'training_sessions_attended', 'api_calls_monthly', 'payment_delays',
            'nps_score', 'executive_engagement', 'renewal_history',
            'engagement_score', 'risk_indicators',
            'company_size_encoded', 'industry_encoded', 
            'customer_maturity_encoded', 'value_segment_encoded'
        ]
        
        X = active_customers[feature_cols]
        y = active_customers['expansion_revenue']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features (use same scaler from churn model)
        X_train_scaled = self.scaler.transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.expansion_model = GradientBoostingRegressor(
            n_estimators=100, random_state=42, learning_rate=0.1
        )
        self.expansion_model.fit(X_train_scaled, y_train)
        
        # Evaluate model
        y_pred = self.expansion_model.predict(X_test_scaled)
        mae = mean_absolute_error(y_test, y_pred)
        
        print(f"\nExpansion Model Performance:")
        print(f"Mean Absolute Error: ${mae:.2f}")
        print(f"Model R² Score: {self.expansion_model.score(X_test_scaled, y_test):.3f}")
        
        # Feature importance
        self.feature_importance['expansion'] = dict(zip(
            feature_cols, self.expansion_model.feature_importances_
        ))
        
        return X_test_scaled, y_test, y_pred
    
    def calculate_health_scores(self, df):
        """
        Calculate comprehensive customer health scores
        """
        feature_cols = [
            'contract_value', 'contract_length', 'days_since_onboarding',
            'monthly_logins', 'features_used', 'support_tickets',
            'training_sessions_attended', 'api_calls_monthly', 'payment_delays',
            'nps_score', 'executive_engagement', 'renewal_history',
            'engagement_score', 'risk_indicators',
            'company_size_encoded', 'industry_encoded', 
            'customer_maturity_encoded', 'value_segment_encoded'
        ]
        
        X = df[feature_cols]
        X_scaled = self.scaler.transform(X)
        
        # Get predictions
        churn_risk = self.churn_model.predict_proba(X_scaled)[:, 1]
        expansion_potential = self.expansion_model.predict(X_scaled)
        
        # Calculate composite health score (0-100)
        health_score = (
            (1 - churn_risk) * 70 +  # 70% weight on retention
            (df['engagement_score'] / df['engagement_score'].max()) * 20 +  # 20% on engagement
            np.clip(df['nps_score'] / 10, 0, 1) * 10  # 10% on satisfaction
        )
        
        # Create results dataframe
        results = pd.DataFrame({
            'customer_id': df['customer_id'],
            'health_score': health_score,
            'churn_risk': churn_risk,
            'expansion_potential': np.maximum(0, expansion_potential),
            'risk_level': pd.cut(churn_risk, 
                               bins=[0, 0.3, 0.7, 1.0], 
                               labels=['Low', 'Medium', 'High']),
            'health_category': pd.cut(health_score, 
                                    bins=[0, 50, 75, 100], 
                                    labels=['At Risk', 'Stable', 'Healthy'])
        })
        
        return results
    
    def generate_insights(self, df, health_scores):
        """
        Generate actionable business insights
        """
        insights = {}
        
        # Merge data
        analysis_df = df.merge(health_scores, on='customer_id')
        
        # Overall portfolio health
        insights['portfolio_summary'] = {
            'total_customers': len(analysis_df),
            'avg_health_score': analysis_df['health_score'].mean(),
            'high_risk_customers': len(analysis_df[analysis_df['risk_level'] == 'High']),
            'total_expansion_opportunity': analysis_df['expansion_potential'].sum(),
            'at_risk_revenue': analysis_df[analysis_df['health_category'] == 'At Risk']['contract_value'].sum()
        }
        
        # Segment analysis
        insights['segment_analysis'] = analysis_df.groupby('company_size').agg({
            'health_score': 'mean',
            'churn_risk': 'mean',
            'expansion_potential': 'sum',
            'contract_value': 'sum'
        }).round(2)
        
        # High-value at-risk customers
        insights['priority_customers'] = analysis_df[
            (analysis_df['contract_value'] > analysis_df['contract_value'].quantile(0.8)) &
            (analysis_df['risk_level'] == 'High')
        ][['customer_id', 'contract_value', 'churn_risk', 'health_score']].head(10)
        
        # Top expansion opportunities
        insights['expansion_opportunities'] = analysis_df[
            analysis_df['health_category'] == 'Healthy'
        ].nlargest(10, 'expansion_potential')[['customer_id', 'contract_value', 'expansion_potential', 'health_score']]
        
        return insights
    
    def create_visualizations(self, df, health_scores, insights):
        """
        Create comprehensive dashboards and visualizations
        """
        analysis_df = df.merge(health_scores, on='customer_id')
        
        # Set up the plotting style
        plt.style.use('seaborn-v0_8')
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('Customer Health Scoring Dashboard', fontsize=16, fontweight='bold')
        
        # 1. Health Score Distribution
        axes[0, 0].hist(analysis_df['health_score'], bins=30, alpha=0.7, color='skyblue', edgecolor='black')
        axes[0, 0].set_title('Health Score Distribution')
        axes[0, 0].set_xlabel('Health Score')
        axes[0, 0].set_ylabel('Number of Customers')
        axes[0, 0].axvline(analysis_df['health_score'].mean(), color='red', linestyle='--', label='Average')
        axes[0, 0].legend()
        
        # 2. Churn Risk by Segment
        segment_risk = analysis_df.groupby('company_size')['churn_risk'].mean()
        axes[0, 1].bar(segment_risk.index, segment_risk.values, color=['lightcoral', 'lightblue', 'lightgreen'])
        axes[0, 1].set_title('Average Churn Risk by Segment')
        axes[0, 1].set_ylabel('Churn Risk')
        axes[0, 1].set_ylim(0, 1)
        
        # 3. Feature Importance (Churn)
        churn_importance = pd.Series(self.feature_importance['churn']).nlargest(8)
        axes[0, 2].barh(range(len(churn_importance)), churn_importance.values)
        axes[0, 2].set_yticks(range(len(churn_importance)))
        axes[0, 2].set_yticklabels([name.replace('_', ' ').title() for name in churn_importance.index])
        axes[0, 2].set_title('Top Churn Risk Factors')
        axes[0, 2].set_xlabel('Importance')
        
        # 4. Health vs Contract Value
        scatter = axes[1, 0].scatter(analysis_df['contract_value'], analysis_df['health_score'], 
                                   c=analysis_df['churn_risk'], cmap='RdYlGn_r', alpha=0.6)
        axes[1, 0].set_title('Health Score vs Contract Value')
        axes[1, 0].set_xlabel('Contract Value ($)')
        axes[1, 0].set_ylabel('Health Score')
        axes[1, 0].set_xscale('log')
        plt.colorbar(scatter, ax=axes[1, 0], label='Churn Risk')
        
        # 5. Risk Level Distribution
        risk_counts = analysis_df['risk_level'].value_counts()
        colors = ['green', 'orange', 'red']
        axes[1, 1].pie(risk_counts.values, labels=risk_counts.index, autopct='%1.1f%%', colors=colors)
        axes[1, 1].set_title('Customer Risk Distribution')
        
        # 6. Expansion Opportunity by Health Category
        expansion_by_health = analysis_df.groupby('health_category')['expansion_potential'].sum()
        axes[1, 2].bar(expansion_by_health.index, expansion_by_health.values, 
                      color=['red', 'orange', 'green'])
        axes[1, 2].set_title('Expansion Opportunity by Health')
        axes[1, 2].set_ylabel('Total Expansion Potential ($)')
        
        plt.tight_layout()
        plt.show()
        
        # Additional correlation heatmap
        plt.figure(figsize=(12, 8))
        correlation_cols = ['health_score', 'churn_risk', 'expansion_potential', 'contract_value', 
                          'monthly_logins', 'features_used', 'nps_score', 'engagement_score']
        correlation_matrix = analysis_df[correlation_cols].corr()
        
        sns.heatmap(correlation_matrix, annot=True, cmap='RdBu_r', center=0, 
                   square=True, fmt='.2f', cbar_kws={'label': 'Correlation'})
        plt.title('Customer Health Metrics Correlation Matrix')
        plt.tight_layout()
        plt.show()
    
    def print_insights_report(self, insights):
        """
        Print comprehensive business insights report
        """
        print("\n" + "="*60)
        print("CUSTOMER HEALTH SCORING - EXECUTIVE SUMMARY")
        print("="*60)
        
        portfolio = insights['portfolio_summary']
        print(f"\n📊 PORTFOLIO OVERVIEW:")
        print(f"   • Total Customers: {portfolio['total_customers']:,}")
        print(f"   • Average Health Score: {portfolio['avg_health_score']:.1f}/100")
        print(f"   • High-Risk Customers: {portfolio['high_risk_customers']:,} ({portfolio['high_risk_customers']/portfolio['total_customers']*100:.1f}%)")
        print(f"   • Revenue at Risk: ${portfolio['at_risk_revenue']:,.0f}")
        print(f"   • Total Expansion Opportunity: ${portfolio['total_expansion_opportunity']:,.0f}")
        
        print(f"\n📈 SEGMENT PERFORMANCE:")
        for segment, data in insights['segment_analysis'].iterrows():
            print(f"   • {segment}:")
            print(f"     - Health Score: {data['health_score']:.1f}")
            print(f"     - Churn Risk: {data['churn_risk']:.1%}")
            print(f"     - Expansion Potential: ${data['expansion_potential']:,.0f}")
        
        print(f"\n🚨 PRIORITY ACTIONS:")
        print(f"   • Monitor {len(insights['priority_customers'])} high-value at-risk customers")
        print(f"   • Pursue {len(insights['expansion_opportunities'])} top expansion opportunities")
        print(f"   • Focus on improving engagement scores for better retention")
        
        print(f"\n💡 KEY RECOMMENDATIONS:")
        print(f"   • Implement proactive outreach for customers with health scores < 50")
        print(f"   • Develop expansion campaigns for healthy, high-engagement customers")
        print(f"   • Improve onboarding process to increase feature adoption")
        print(f"   • Monitor support ticket trends as early churn indicators")

def main():
    """
    Main execution function - demonstrate the complete workflow
    """
    print("🚀 Customer Health Scoring Model - Portfolio Demonstration")
    print("=" * 65)
    
    # Initialize the system
    health_scorer = CustomerHealthScoring()
    
    # Generate sample data
    print("\n1. Generating sample customer data...")
    customer_data = health_scorer.generate_sample_data(n_customers=1000)
    print(f"   ✓ Generated data for {len(customer_data)} customers")
    
    # Engineer features
    print("\n2. Engineering advanced features...")
    customer_data = health_scorer.engineer_features(customer_data)
    print("   ✓ Created engagement scores, risk indicators, and segments")
    
    # Train models
    print("\n3. Training machine learning models...")
    print("\n   🤖 Training churn prediction model...")
    health_scorer.train_churn_model(customer_data)
    
    print("\n   🤖 Training expansion opportunity model...")
    health_scorer.train_expansion_model(customer_data)
    
    # Calculate health scores
    print("\n4. Calculating customer health scores...")
    health_scores = health_scorer.calculate_health_scores(customer_data)
    print("   ✓ Computed comprehensive health scores for all customers")
    
    # Generate insights
    print("\n5. Generating business insights...")
    insights = health_scorer.generate_insights(customer_data, health_scores)
    
    # Create visualizations
    print("\n6. Creating visualizations...")
    health_scorer.create_visualizations(customer_data, health_scores, insights)
    
    # Print insights report
    health_scorer.print_insights_report(insights)
    
    print("\n" + "="*65)
    print("✅ Customer Health Scoring Analysis Complete!")
    print("="*65)
    
    return health_scorer, customer_data, health_scores, insights

if __name__ == "__main__":
    # Run the complete demonstration
    model, data, scores, business_insights = main()
    
    # Save results for further analysis
    print(f"\n💾 Saving results...")
    scores.to_csv('/mnt/user-data/outputs/customer_health_scores.csv', index=False)
    print("   ✓ Health scores saved to customer_health_scores.csv")
