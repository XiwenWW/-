#!/usr/bin/env python3
"""
WeCom T+30 Analysis Pipeline

Comprehensive analysis framework for customer behavior prediction,
cohort analysis, and business insights within T+30 timeframe
"""

import json
import csv
import os
from datetime import datetime, timedelta
from collections import defaultdict, Counter
from typing import Dict, List, Tuple, Any

class T30AnalysisPipeline:
    """T+30客户分析流水线"""
    
    def __init__(self, data_file: str):
        """初始化分析管道"""
        self.data_file = data_file
        self.customers = self.load_customer_data()
        self.analysis_results = {}
        
        print(f"Loaded {len(self.customers)} customers for T+30 analysis")
    
    def load_customer_data(self) -> List[Dict]:
        """加载客户数据"""
        with open(self.data_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def cohort_analysis(self) -> Dict:
        """队列分析"""
        print("Performing cohort analysis...")
        
        cohorts = defaultdict(list)
        
        # 按注册时间分组
        for customer in self.customers:
            days_since_reg = customer.get('days_since_registration', 0)
            
            if days_since_reg <= 30:
                cohort = 'New (0-30 days)'
            elif days_since_reg <= 90:
                cohort = 'Growing (31-90 days)'
            elif days_since_reg <= 180:
                cohort = 'Mature (91-180 days)'
            else:
                cohort = 'Veteran (180+ days)'
            
            cohorts[cohort].append(customer)
        
        # 计算每个队列的指标
        cohort_metrics = {}
        for cohort_name, customers in cohorts.items():
            if not customers:
                continue
                
            # 基础指标
            total_customers = len(customers)
            avg_aum = sum(c['aum'] for c in customers) / total_customers
            
            # 预测指标
            predicted_converts = sum(c.get('predicted_conversion_prob', 0) for c in customers)
            predicted_churns = sum(c.get('predicted_churn_prob', 0) for c in customers)
            
            # 实际指标（基于历史数据）
            actual_converts = sum(1 for c in customers if c.get('will_convert_t30', False))
            actual_churns = sum(1 for c in customers if c.get('will_churn_t30', False))
            
            # 参与度指标
            avg_interactions = sum(c.get('total_interactions', 0) for c in customers) / total_customers
            avg_satisfaction = sum(c.get('satisfaction_score', 0) for c in customers) / total_customers
            avg_sentiment = sum(c.get('avg_sentiment', 0) for c in customers) / total_customers
            
            cohort_metrics[cohort_name] = {
                'total_customers': total_customers,
                'avg_aum': round(avg_aum, 2),
                'predicted_conversion_rate': round(predicted_converts / total_customers, 3),
                'predicted_churn_rate': round(predicted_churns / total_customers, 3),
                'actual_conversion_rate': round(actual_converts / total_customers, 3),
                'actual_churn_rate': round(actual_churns / total_customers, 3),
                'avg_interactions': round(avg_interactions, 1),
                'avg_satisfaction': round(avg_satisfaction, 2),
                'avg_sentiment': round(avg_sentiment, 3)
            }
        
        return cohort_metrics
    
    def aum_segment_analysis(self) -> Dict:
        """AUM分群分析"""
        print("Performing AUM segment analysis...")
        
        segments = defaultdict(list)
        for customer in self.customers:
            segments[customer['aum_group']].append(customer)
        
        segment_metrics = {}
        for segment_name, customers in segments.items():
            if not customers:
                continue
            
            total_customers = len(customers)
            
            # 资产指标
            total_aum = sum(c['aum'] for c in customers)
            avg_aum = total_aum / total_customers
            median_aum = sorted([c['aum'] for c in customers])[total_customers // 2]
            
            # 预测指标
            predicted_conversion_rate = sum(c.get('predicted_conversion_prob', 0) for c in customers) / total_customers
            predicted_churn_rate = sum(c.get('predicted_churn_prob', 0) for c in customers) / total_customers
            
            # 行为指标
            avg_interactions = sum(c.get('total_interactions', 0) for c in customers) / total_customers
            avg_session_duration = sum(c.get('avg_session_duration', 0) for c in customers) / total_customers
            
            # 情感指标
            avg_sentiment = sum(c.get('avg_sentiment', 0) for c in customers) / total_customers
            avg_satisfaction = sum(c.get('satisfaction_score', 0) for c in customers) / total_customers
            
            # 客户状态分布
            state_distribution = Counter(c.get('customer_state', 'neutral') for c in customers)
            
            # 风险容忍度分布
            risk_distribution = Counter(c.get('risk_tolerance', 'conservative') for c in customers)
            
            segment_metrics[segment_name] = {
                'customer_count': total_customers,
                'total_aum': round(total_aum, 2),
                'avg_aum': round(avg_aum, 2),
                'median_aum': round(median_aum, 2),
                'predicted_conversion_rate': round(predicted_conversion_rate, 3),
                'predicted_churn_rate': round(predicted_churn_rate, 3),
                'avg_interactions': round(avg_interactions, 1),
                'avg_session_duration': round(avg_session_duration, 1),
                'avg_sentiment': round(avg_sentiment, 3),
                'avg_satisfaction': round(avg_satisfaction, 2),
                'customer_state_distribution': dict(state_distribution),
                'risk_tolerance_distribution': dict(risk_distribution)
            }
        
        return segment_metrics
    
    def customer_journey_analysis(self) -> Dict:
        """客户旅程分析"""
        print("Performing customer journey analysis...")
        
        # 分析客户状态转换
        journey_stages = {
            'acquisition': [],  # 新获客户
            'activation': [],   # 激活客户
            'engagement': [],   # 参与客户
            'conversion': [],   # 转化客户
            'retention': [],    # 留存客户
            'churn_risk': []    # 流失风险客户
        }
        
        for customer in self.customers:
            days_since_reg = customer.get('days_since_registration', 0)
            interactions = customer.get('total_interactions', 0)
            predicted_conversion = customer.get('predicted_conversion_prob', 0)
            predicted_churn = customer.get('predicted_churn_prob', 0)
            
            # 分类客户到不同阶段
            if days_since_reg <= 7:
                journey_stages['acquisition'].append(customer)
            elif interactions <= 2:
                journey_stages['activation'].append(customer)
            elif predicted_churn > 0.4:
                journey_stages['churn_risk'].append(customer)
            elif predicted_conversion > 0.6:
                journey_stages['conversion'].append(customer)
            elif interactions > 5:
                journey_stages['engagement'].append(customer)
            else:
                journey_stages['retention'].append(customer)
        
        # 计算每个阶段的指标
        journey_metrics = {}
        for stage, customers in journey_stages.items():
            if not customers:
                journey_metrics[stage] = {'customer_count': 0}
                continue
            
            total_customers = len(customers)
            avg_aum = sum(c['aum'] for c in customers) / total_customers
            avg_conversion_prob = sum(c.get('predicted_conversion_prob', 0) for c in customers) / total_customers
            avg_churn_prob = sum(c.get('predicted_churn_prob', 0) for c in customers) / total_customers
            
            journey_metrics[stage] = {
                'customer_count': total_customers,
                'percentage': round(total_customers / len(self.customers) * 100, 1),
                'avg_aum': round(avg_aum, 2),
                'avg_conversion_probability': round(avg_conversion_prob, 3),
                'avg_churn_probability': round(avg_churn_prob, 3)
            }
        
        return journey_metrics
    
    def risk_analysis(self) -> Dict:
        """风险分析"""
        print("Performing risk analysis...")
        
        # 识别高风险客户
        high_churn_risk = [c for c in self.customers if c.get('predicted_churn_prob', 0) > 0.5]
        low_conversion_risk = [c for c in self.customers if c.get('predicted_conversion_prob', 0) < 0.2]
        negative_sentiment = [c for c in self.customers if c.get('avg_sentiment', 0) < -0.3]
        low_satisfaction = [c for c in self.customers if c.get('satisfaction_score', 0) < 3.0]
        
        # 计算财务影响
        total_aum = sum(c['aum'] for c in self.customers)
        at_risk_aum = sum(c['aum'] for c in high_churn_risk)
        
        # 按AUM组分析风险
        aum_risk_analysis = {}
        for aum_group in ['1K', '5W', '20W']:
            group_customers = [c for c in self.customers if c['aum_group'] == aum_group]
            group_high_risk = [c for c in group_customers if c.get('predicted_churn_prob', 0) > 0.5]
            
            if group_customers:
                risk_rate = len(group_high_risk) / len(group_customers)
                aum_at_risk = sum(c['aum'] for c in group_high_risk)
                
                aum_risk_analysis[aum_group] = {
                    'total_customers': len(group_customers),
                    'high_risk_customers': len(group_high_risk),
                    'risk_rate': round(risk_rate, 3),
                    'aum_at_risk': round(aum_at_risk, 2)
                }
        
        return {
            'high_churn_risk_customers': len(high_churn_risk),
            'low_conversion_customers': len(low_conversion_risk),
            'negative_sentiment_customers': len(negative_sentiment),
            'low_satisfaction_customers': len(low_satisfaction),
            'total_aum': round(total_aum, 2),
            'aum_at_risk': round(at_risk_aum, 2),
            'aum_risk_percentage': round(at_risk_aum / total_aum * 100, 2),
            'aum_group_risk_analysis': aum_risk_analysis
        }
    
    def opportunity_analysis(self) -> Dict:
        """机会分析"""
        print("Performing opportunity analysis...")
        
        # 识别高潜力客户
        high_conversion_potential = [c for c in self.customers if c.get('predicted_conversion_prob', 0) > 0.7]
        satisfied_customers = [c for c in self.customers if c.get('satisfaction_score', 0) > 4.0]
        engaged_customers = [c for c in self.customers if c.get('total_interactions', 0) > 8]
        positive_sentiment = [c for c in self.customers if c.get('avg_sentiment', 0) > 0.3]
        
        # 计算潜在收益
        high_potential_aum = sum(c['aum'] for c in high_conversion_potential)
        
        # 交叉销售机会分析
        cross_sell_opportunities = defaultdict(int)
        for customer in self.customers:
            aum_group = customer['aum_group']
            if customer.get('predicted_conversion_prob', 0) > 0.5:
                if aum_group == '1K' and customer['aum'] > 8000:
                    cross_sell_opportunities['1K_to_5W'] += 1
                elif aum_group == '5W' and customer['aum'] > 400000:
                    cross_sell_opportunities['5W_to_20W'] += 1
        
        # 推荐策略
        recommendations = []
        if len(high_conversion_potential) > 0:
            recommendations.append(f"Focus on {len(high_conversion_potential)} high-conversion customers")
        if cross_sell_opportunities['1K_to_5W'] > 0:
            recommendations.append(f"Upgrade {cross_sell_opportunities['1K_to_5W']} 1K customers to 5W")
        if cross_sell_opportunities['5W_to_20W'] > 0:
            recommendations.append(f"Upgrade {cross_sell_opportunities['5W_to_20W']} 5W customers to 20W")
        
        return {
            'high_conversion_potential_customers': len(high_conversion_potential),
            'satisfied_customers': len(satisfied_customers),
            'engaged_customers': len(engaged_customers),
            'positive_sentiment_customers': len(positive_sentiment),
            'high_potential_aum': round(high_potential_aum, 2),
            'cross_sell_opportunities': dict(cross_sell_opportunities),
            'strategic_recommendations': recommendations
        }
    
    def generate_insights(self) -> List[str]:
        """生成业务洞察"""
        insights = []
        
        # 从各项分析中提取洞察
        cohort_analysis = self.analysis_results.get('cohort_analysis', {})
        segment_analysis = self.analysis_results.get('aum_segment_analysis', {})
        risk_analysis = self.analysis_results.get('risk_analysis', {})
        opportunity_analysis = self.analysis_results.get('opportunity_analysis', {})
        
        # 队列洞察
        if cohort_analysis:
            new_customers = cohort_analysis.get('New (0-30 days)', {})
            if new_customers.get('predicted_churn_rate', 0) > 0.3:
                insights.append("新客户流失风险较高，需要加强早期参与策略")
        
        # 分群洞察
        if segment_analysis:
            for segment, metrics in segment_analysis.items():
                if metrics.get('predicted_conversion_rate', 0) > 0.6:
                    insights.append(f"{segment}组客户转化潜力大，建议重点投入")
                if metrics.get('avg_sentiment', 0) < -0.2:
                    insights.append(f"{segment}组客户情感偏负面，需要改善服务体验")
        
        # 风险洞察
        if risk_analysis:
            aum_risk_pct = risk_analysis.get('aum_risk_percentage', 0)
            if aum_risk_pct > 15:
                insights.append(f"有{aum_risk_pct:.1f}%的资产面临流失风险，需要紧急干预")
        
        # 机会洞察
        if opportunity_analysis:
            cross_sell = opportunity_analysis.get('cross_sell_opportunities', {})
            total_upgrade_opportunity = sum(cross_sell.values())
            if total_upgrade_opportunity > 50:
                insights.append(f"发现{total_upgrade_opportunity}个客户升级机会，可增加AUM")
        
        return insights
    
    def run_full_analysis(self) -> Dict:
        """运行完整分析"""
        print("🔍 Starting comprehensive T+30 analysis...")
        
        # 执行各项分析
        self.analysis_results = {
            'cohort_analysis': self.cohort_analysis(),
            'aum_segment_analysis': self.aum_segment_analysis(),
            'customer_journey_analysis': self.customer_journey_analysis(),
            'risk_analysis': self.risk_analysis(),
            'opportunity_analysis': self.opportunity_analysis()
        }
        
        # 生成洞察
        self.analysis_results['business_insights'] = self.generate_insights()
        
        # 添加元数据
        self.analysis_results['metadata'] = {
            'analysis_date': datetime.now().isoformat(),
            'total_customers_analyzed': len(self.customers),
            'analysis_version': '1.0'
        }
        
        print("✅ T+30 analysis completed!")
        return self.analysis_results
    
    def save_results(self, output_file: str):
        """保存分析结果"""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.analysis_results, f, ensure_ascii=False, indent=2)
        print(f"📊 Analysis results saved to {output_file}")
    
    def print_summary(self):
        """打印分析摘要"""
        print("\n" + "="*50)
        print("📈 T+30 ANALYSIS SUMMARY")
        print("="*50)
        
        # 基础统计
        total_customers = len(self.customers)
        total_aum = sum(c['aum'] for c in self.customers)
        print(f"\n📊 Overall Metrics:")
        print(f"   Total Customers: {total_customers:,}")
        print(f"   Total AUM: ¥{total_aum:,.2f}")
        
        # AUM分群摘要
        if 'aum_segment_analysis' in self.analysis_results:
            print(f"\n💰 AUM Segment Analysis:")
            for segment, metrics in self.analysis_results['aum_segment_analysis'].items():
                print(f"   {segment} Group: {metrics['customer_count']} customers, "
                      f"Avg AUM ¥{metrics['avg_aum']:,.2f}, "
                      f"Conv Rate {metrics['predicted_conversion_rate']:.1%}")
        
        # 风险摘要
        if 'risk_analysis' in self.analysis_results:
            risk = self.analysis_results['risk_analysis']
            print(f"\n⚠️  Risk Analysis:")
            print(f"   High Churn Risk: {risk['high_churn_risk_customers']} customers")
            print(f"   AUM at Risk: ¥{risk['aum_at_risk']:,.2f} ({risk['aum_risk_percentage']:.1f}%)")
        
        # 机会摘要
        if 'opportunity_analysis' in self.analysis_results:
            opp = self.analysis_results['opportunity_analysis']
            print(f"\n🚀 Opportunities:")
            print(f"   High Potential Customers: {opp['high_conversion_potential_customers']}")
            print(f"   High Potential AUM: ¥{opp['high_potential_aum']:,.2f}")
        
        # 业务洞察
        if 'business_insights' in self.analysis_results:
            print(f"\n💡 Key Insights:")
            for i, insight in enumerate(self.analysis_results['business_insights'], 1):
                print(f"   {i}. {insight}")

def main():
    """主函数"""
    print("🚀 Starting WeCom T+30 Analysis Pipeline...")
    
    # 初始化分析管道
    pipeline = T30AnalysisPipeline('data/customers_analyzed.json')
    
    # 运行完整分析
    results = pipeline.run_full_analysis()
    
    # 保存结果
    pipeline.save_results('analysis/t30_analysis_results.json')
    
    # 打印摘要
    pipeline.print_summary()
    
    print(f"\n🎯 Analysis complete! Check 'analysis/t30_analysis_results.json' for detailed results.")

if __name__ == "__main__":
    main()