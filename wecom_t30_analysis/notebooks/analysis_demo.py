#!/usr/bin/env python3
"""
WeCom T+30 Analysis Demo Script

A comprehensive demonstration of the analysis capabilities
"""

import json
import os
from collections import defaultdict, Counter
from datetime import datetime

def load_analysis_data():
    """Load analysis results and customer data"""
    # Load the analysis results
    with open('../analysis/t30_analysis_results.json', 'r', encoding='utf-8') as f:
        analysis_results = json.load(f)

    # Load the detailed customer data
    with open('../data/customers_analyzed.json', 'r', encoding='utf-8') as f:
        customers_data = json.load(f)

    print(f"✅ Loaded analysis results with {len(customers_data)} customers")
    print(f"📅 Analysis date: {analysis_results['metadata']['analysis_date'][:10]}")
    print(f"🔧 Analysis version: {analysis_results['metadata']['analysis_version']}")
    
    return analysis_results, customers_data

def demo_aum_analysis(analysis_results):
    """Demonstrate AUM segment analysis"""
    print("\n💰 AUM SEGMENT ANALYSIS DEMO")
    print("=" * 50)
    
    aum_analysis = analysis_results['aum_segment_analysis']
    
    for segment, metrics in aum_analysis.items():
        print(f"\n📊 {segment} Group:")
        print(f"   Customer Count: {metrics['customer_count']:,}")
        print(f"   Total AUM: ¥{metrics['total_aum']:,.2f}")
        print(f"   Average AUM: ¥{metrics['avg_aum']:,.2f}")
        print(f"   Predicted Conversion Rate: {metrics['predicted_conversion_rate']:.1%}")
        print(f"   Predicted Churn Rate: {metrics['predicted_churn_rate']:.1%}")
        print(f"   Average Satisfaction: {metrics['avg_satisfaction']:.2f}/5.0")
        print(f"   Average Sentiment: {metrics['avg_sentiment']:.3f}")

def demo_journey_analysis(analysis_results):
    """Demonstrate customer journey analysis"""
    print("\n🛤️ CUSTOMER JOURNEY ANALYSIS DEMO")
    print("=" * 50)
    
    journey_analysis = analysis_results['customer_journey_analysis']
    
    stage_emojis = {
        'acquisition': '🎯',
        'activation': '⚡', 
        'engagement': '💬',
        'conversion': '💰',
        'retention': '🔄',
        'churn_risk': '⚠️'
    }
    
    for stage, metrics in journey_analysis.items():
        emoji = stage_emojis.get(stage, '📍')
        print(f"\n{emoji} {stage.title()} Stage:")
        print(f"   Customer Count: {metrics.get('customer_count', 0):,} ({metrics.get('percentage', 0):.1f}%)")
        print(f"   Average AUM: ¥{metrics.get('avg_aum', 0):,.2f}")
        print(f"   Avg Conversion Probability: {metrics.get('avg_conversion_probability', 0):.1%}")
        print(f"   Avg Churn Probability: {metrics.get('avg_churn_probability', 0):.1%}")

def demo_risk_analysis(analysis_results):
    """Demonstrate risk analysis"""
    print("\n⚠️ RISK ANALYSIS DEMO")
    print("=" * 50)
    
    risk_analysis = analysis_results['risk_analysis']
    
    print(f"\n📊 Overall Risk Metrics:")
    print(f"   Total AUM: ¥{risk_analysis['total_aum']:,.2f}")
    print(f"   AUM at Risk: ¥{risk_analysis['aum_at_risk']:,.2f}")
    print(f"   Risk Percentage: {risk_analysis['aum_risk_percentage']:.1f}%")
    print(f"   High Churn Risk Customers: {risk_analysis['high_churn_risk_customers']:,}")
    print(f"   Low Satisfaction Customers: {risk_analysis['low_satisfaction_customers']:,}")

def demo_opportunity_analysis(analysis_results):
    """Demonstrate opportunity analysis"""
    print("\n🚀 OPPORTUNITY ANALYSIS DEMO")
    print("=" * 50)
    
    opp_analysis = analysis_results['opportunity_analysis']
    
    print(f"\n📊 Growth Opportunities:")
    print(f"   High Conversion Potential: {opp_analysis['high_conversion_potential_customers']:,} customers")
    print(f"   High Potential AUM: ¥{opp_analysis['high_potential_aum']:,.2f}")
    print(f"   Satisfied Customers: {opp_analysis['satisfied_customers']:,}")
    print(f"   Engaged Customers: {opp_analysis['engaged_customers']:,}")
    
    print(f"\n📈 Cross-sell Opportunities:")
    cross_sell = opp_analysis['cross_sell_opportunities']
    for opportunity, count in cross_sell.items():
        if opportunity == '1K_to_5W':
            print(f"   1K → 5W Upgrade: {count} customers")
        elif opportunity == '5W_to_20W':
            print(f"   5W → 20W Upgrade: {count} customers")
    
    print(f"\n🎯 Strategic Recommendations:")
    for i, rec in enumerate(opp_analysis['strategic_recommendations'], 1):
        print(f"   {i}. {rec}")

def demo_custom_analysis(customers_data):
    """Demonstrate custom analysis capabilities"""
    print("\n🔍 CUSTOM ANALYSIS DEMO")
    print("=" * 50)
    
    # Find high-value opportunities
    high_value_opps = []
    for customer in customers_data:
        if (customer['aum'] > 100000 and  # High AUM
            customer.get('predicted_conversion_prob', 0) > 0.6 and  # High conversion potential
            customer.get('predicted_churn_prob', 0) < 0.3):  # Low churn risk
            high_value_opps.append(customer)
    
    print(f"\n🎯 HIGH-VALUE OPPORTUNITIES")
    print(f"Found {len(high_value_opps)} high-value opportunity customers")
    
    if high_value_opps:
        total_aum = sum(c['aum'] for c in high_value_opps)
        avg_conversion = sum(c.get('predicted_conversion_prob', 0) for c in high_value_opps) / len(high_value_opps)
        
        print(f"Total AUM: ¥{total_aum:,.2f}")
        print(f"Average Conversion Probability: {avg_conversion:.1%}")
        
        # Show top 3 opportunities
        sorted_opps = sorted(high_value_opps, key=lambda x: x['aum'], reverse=True)
        print(f"\nTop 3 opportunities:")
        for i, customer in enumerate(sorted_opps[:3], 1):
            print(f"   {i}. {customer['customer_id']}: ¥{customer['aum']:,.2f} AUM, "
                  f"{customer.get('predicted_conversion_prob', 0):.1%} conv prob")

def demo_sentiment_analysis(customers_data):
    """Demonstrate sentiment analysis"""
    print("\n😊 SENTIMENT ANALYSIS DEMO")
    print("=" * 50)
    
    sentiment_by_group = defaultdict(list)
    
    for customer in customers_data:
        aum_group = customer['aum_group']
        sentiment = customer.get('avg_sentiment', 0)
        sentiment_by_group[aum_group].append(sentiment)
    
    for group, sentiments in sentiment_by_group.items():
        if sentiments:
            avg_sentiment = sum(sentiments) / len(sentiments)
            positive_count = sum(1 for s in sentiments if s > 0.1)
            negative_count = sum(1 for s in sentiments if s < -0.1)
            neutral_count = len(sentiments) - positive_count - negative_count
            
            print(f"\n{group} Group Sentiment:")
            print(f"   Average Sentiment: {avg_sentiment:.3f}")
            print(f"   Positive: {positive_count:,} ({positive_count/len(sentiments):.1%})")
            print(f"   Neutral: {neutral_count:,} ({neutral_count/len(sentiments):.1%})")
            print(f"   Negative: {negative_count:,} ({negative_count/len(sentiments):.1%})")

def generate_executive_summary(analysis_results, customers_data):
    """Generate executive summary"""
    print("\n📋 EXECUTIVE SUMMARY")
    print("=" * 50)
    
    total_customers = len(customers_data)
    total_aum = sum(c['aum'] for c in customers_data)
    
    # Key metrics
    avg_conversion = sum(c.get('predicted_conversion_prob', 0) for c in customers_data) / total_customers
    avg_churn = sum(c.get('predicted_churn_prob', 0) for c in customers_data) / total_customers
    
    print(f"Analysis Period: T+30 Customer Intelligence Report")
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    print(f"\n📊 Key Performance Indicators:")
    print(f"   • Total Customer Base: {total_customers:,} customers")
    print(f"   • Total Assets Under Management: ¥{total_aum:,.2f}")
    print(f"   • Overall Predicted Conversion Rate: {avg_conversion:.1%}")
    print(f"   • Overall Predicted Churn Rate: {avg_churn:.1%}")
    
    # AUM segment performance
    aum_analysis = analysis_results['aum_segment_analysis']
    print(f"\n💰 AUM Segment Performance:")
    for segment, metrics in aum_analysis.items():
        print(f"   • {segment} Group: {metrics['customer_count']:,} customers, "
              f"{metrics['predicted_conversion_rate']:.1%} conversion")
    
    # Growth opportunities
    opp = analysis_results['opportunity_analysis']
    print(f"\n🚀 Growth Opportunities:")
    print(f"   • High-Potential Customers: {opp['high_conversion_potential_customers']:,}")
    print(f"   • Cross-sell Opportunities: {sum(opp['cross_sell_opportunities'].values())} customers")
    print(f"   • Potential AUM Growth: ¥{opp['high_potential_aum']:,.2f}")
    
    # Risk assessment
    risk = analysis_results['risk_analysis']
    print(f"\n⚠️ Risk Assessment:")
    print(f"   • AUM at Risk: ¥{risk['aum_at_risk']:,.2f} ({risk['aum_risk_percentage']:.1f}%)")
    print(f"   • High Churn Risk: {risk['high_churn_risk_customers']} customers")
    
    # Strategic recommendations
    print(f"\n💡 Key Strategic Insights:")
    for i, insight in enumerate(analysis_results['business_insights'][:3], 1):
        print(f"   {i}. {insight}")

def main():
    """Main demo function"""
    print("🚀 WeCom T+30 Analysis Comprehensive Demo")
    print("=" * 60)
    
    # Load data
    analysis_results, customers_data = load_analysis_data()
    
    # Run demonstrations
    demo_aum_analysis(analysis_results)
    demo_journey_analysis(analysis_results)
    demo_risk_analysis(analysis_results)
    demo_opportunity_analysis(analysis_results)
    demo_custom_analysis(customers_data)
    demo_sentiment_analysis(customers_data)
    generate_executive_summary(analysis_results, customers_data)
    
    print("\n🎉 Demo completed! Check the dashboard at ../visualization/dashboard.html")
    print("📊 For more detailed exploration, see the analysis results files")

if __name__ == "__main__":
    main()