"""
Customer Health Scoring - Quick Demo
===================================
Simplified version for immediate execution and results preview
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, roc_auc_score
import warnings
warnings.filterwarnings('ignore')

def create_sample_data():
    """Generate realistic customer data"""
    np.random.seed(42)
    n_customers = 500
    
    data = pd.DataFrame({
        'customer_id': range(1, n_customers + 1),
        'contract_value': np.random.lognormal(mean=9, sigma=0.8, size=n_customers),
        'monthly_logins': np.random.poisson(lam=15, size=n_customers),
        'features_used': np.random.randint(1, 20, n_customers),
        'support_tickets': np.random.poisson(lam=2, size=n_customers),
        'nps_score': np.random.normal(loc=7, scale=2, size=n_customers).clip(0, 10),
        'days_since_onboarding': np.random.randint(30, 1095, n_customers),
        'payment_delays': np.random.poisson(lam=0.5, size=n_customers)
    })
    
    # Create realistic churn probability
    churn_prob = (
        0.3 * (data['monthly_logins'] < 5) +
        0.25 * (data['nps_score'] < 5) +
        0.2 * (data['support_tickets'] > 5) +
        0.15 * (data['payment_delays'] > 2) +
        0.1 * np.random.random(n_customers)
    ).clip(0, 1)
    
    data['churned'] = np.random.binomial(1, churn_prob)
    
    # Engineering features
    data['engagement_score'] = (
        data['monthly_logins'] * 0.4 +
        data['features_used'] * 0.6
    )
    
    data['risk_indicators'] = (
        data['support_tickets'] +
        data['payment_delays'] * 2 +
        (data['nps_score'] < 6).astype(int) * 3
    )
    
    return data

def train_and_score():
    """Complete pipeline demonstration"""
    print("🚀 Customer Health Scoring Demo")
    print("=" * 40)
    
    # Create data
    print("📊 Generating customer data...")
    df = create_sample_data()
    print(f"   ✓ Created dataset with {len(df)} customers")
    
    # Prepare features
    feature_cols = ['contract_value', 'monthly_logins', 'features_used', 
                   'support_tickets', 'nps_score', 'days_since_onboarding',
                   'payment_delays', 'engagement_score', 'risk_indicators']
    
    X = df[feature_cols]
    y = df['churned']
    
    # Split and scale
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train model
    print("\n🤖 Training churn prediction model...")
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train_scaled, y_train)
    
    # Evaluate
    y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
    roc_score = roc_auc_score(y_test, y_pred_proba)
    
    print(f"   ✓ Model trained with ROC-AUC: {roc_score:.3f}")
    
    # Calculate health scores for all customers
    print("\n📈 Calculating health scores...")
    X_all_scaled = scaler.transform(X)
    churn_risk = model.predict_proba(X_all_scaled)[:, 1]
    
    # Health score formula
    health_score = (
        (1 - churn_risk) * 70 +  # 70% retention weight
        (df['engagement_score'] / df['engagement_score'].max()) * 20 +  # 20% engagement
        (df['nps_score'] / 10) * 10  # 10% satisfaction
    )
    
    # Create results
    results = pd.DataFrame({
        'customer_id': df['customer_id'],
        'health_score': health_score.round(1),
        'churn_risk': (churn_risk * 100).round(1),
        'contract_value': df['contract_value'].round(0),
        'engagement_score': df['engagement_score'].round(1),
        'nps_score': df['nps_score'].round(1),
        'risk_level': pd.cut(churn_risk, bins=[0, 0.3, 0.7, 1.0], labels=['Low', 'Medium', 'High'])
    })
    
    # Business insights
    print("\n📊 BUSINESS INSIGHTS:")
    print("=" * 30)
    
    total_customers = len(results)
    avg_health = results['health_score'].mean()
    high_risk_count = len(results[results['risk_level'] == 'High'])
    at_risk_revenue = results[results['risk_level'] == 'High']['contract_value'].sum()
    
    print(f"Total Customers: {total_customers}")
    print(f"Average Health Score: {avg_health:.1f}/100")
    print(f"High-Risk Customers: {high_risk_count} ({high_risk_count/total_customers*100:.1f}%)")
    print(f"Revenue at Risk: ${at_risk_revenue:,.0f}")
    
    # Feature importance
    print(f"\n🔍 TOP CHURN RISK FACTORS:")
    importance = pd.Series(model.feature_importances_, index=feature_cols).sort_values(ascending=False)
    for i, (feature, imp) in enumerate(importance.head(5).items(), 1):
        print(f"{i}. {feature.replace('_', ' ').title()}: {imp:.3f}")
    
    # Priority customers
    print(f"\n🚨 TOP PRIORITY CUSTOMERS (High Risk + High Value):")
    priority = results[
        (results['risk_level'] == 'High') & 
        (results['contract_value'] > results['contract_value'].quantile(0.8))
    ].nlargest(5, 'contract_value')
    
    for _, customer in priority.iterrows():
        print(f"   Customer {int(customer['customer_id'])}: ${customer['contract_value']:,.0f} contract, "
              f"{customer['churn_risk']:.1f}% churn risk, {customer['health_score']:.1f} health score")
    
    # Top healthy customers (expansion opportunities)
    print(f"\n💰 TOP EXPANSION OPPORTUNITIES (Healthy + High Value):")
    expansion = results[
        (results['risk_level'] == 'Low') & 
        (results['health_score'] > 80)
    ].nlargest(5, 'contract_value')
    
    for _, customer in expansion.iterrows():
        print(f"   Customer {int(customer['customer_id'])}: ${customer['contract_value']:,.0f} contract, "
              f"{customer['health_score']:.1f} health score, {customer['engagement_score']:.1f} engagement")
    
    print(f"\n✅ Analysis Complete! Health scores calculated for all {total_customers} customers.")
    
    # Save results
    results.to_csv('demo_health_scores.csv', index=False)
    print(f"📁 Results saved to: demo_health_scores.csv")
    
    return results, model, importance

if __name__ == "__main__":
    results, model, feature_importance = train_and_score()
