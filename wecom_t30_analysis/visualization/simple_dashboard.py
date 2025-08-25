#!/usr/bin/env python3
"""
WeCom T+30 Simple Dashboard Generator

Creates a simple HTML dashboard without complex formatting issues
"""

import json
import os
from datetime import datetime

class SimpleDashboard:
    """简单仪表板生成器"""
    
    def __init__(self, analysis_results_file: str):
        """初始化仪表板"""
        with open(analysis_results_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
    
    def generate_html(self) -> str:
        """生成HTML内容"""
        aum_analysis = self.data.get('aum_segment_analysis', {})
        risk_analysis = self.data.get('risk_analysis', {})
        opp_analysis = self.data.get('opportunity_analysis', {})
        journey_analysis = self.data.get('customer_journey_analysis', {})
        insights = self.data.get('business_insights', [])
        
        # 计算总体指标
        total_customers = sum(segment.get('customer_count', 0) for segment in aum_analysis.values())
        total_aum = sum(segment.get('total_aum', 0) for segment in aum_analysis.values())
        
        html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WeCom T+30 Customer Analysis Dashboard</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        .header {{ text-align: center; background: #2c3e50; color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
        .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }}
        .card {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .card h3 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; margin-bottom: 15px; }}
        .metric {{ display: flex; justify-content: space-between; margin: 10px 0; padding: 8px 0; border-bottom: 1px solid #eee; }}
        .metric:last-child {{ border-bottom: none; }}
        .metric-label {{ font-weight: 500; }}
        .metric-value {{ font-weight: bold; }}
        .positive {{ color: #27ae60; }}
        .negative {{ color: #e74c3c; }}
        .warning {{ color: #f39c12; }}
        .progress-bar {{ width: 100%; height: 6px; background: #eee; border-radius: 3px; margin: 5px 0; }}
        .progress-fill {{ height: 100%; background: #3498db; border-radius: 3px; transition: width 0.5s ease; }}
        .insight-item {{ background: #f8f9fa; padding: 10px; margin: 8px 0; border-left: 3px solid #3498db; border-radius: 0 5px 5px 0; }}
        .section {{ margin: 30px 0; }}
        .section h2 {{ color: #2c3e50; margin-bottom: 20px; }}
        .bar-chart {{ display: flex; align-items: end; gap: 10px; height: 150px; margin: 20px 0; }}
        .bar {{ background: #3498db; color: white; padding: 5px; text-align: center; border-radius: 3px 3px 0 0; min-width: 60px; }}
        .chart-label {{ text-align: center; margin-top: 5px; font-size: 0.9em; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 WeCom T+30 Customer Analysis Dashboard</h1>
            <p>Comprehensive Customer Intelligence & Prediction System</p>
            <p style="margin-top: 10px; opacity: 0.8;">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>

        <!-- Overall Metrics -->
        <div class="section">
            <h2>📊 Overall Performance</h2>
            <div class="grid">
                <div class="card">
                    <h3>Key Metrics</h3>
                    <div class="metric">
                        <span class="metric-label">Total Customers</span>
                        <span class="metric-value">{total_customers:,}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Total AUM</span>
                        <span class="metric-value">¥{total_aum:,.2f}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">High Risk Customers</span>
                        <span class="metric-value warning">{risk_analysis.get('high_churn_risk_customers', 0):,}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">High Potential Customers</span>
                        <span class="metric-value positive">{opp_analysis.get('high_conversion_potential_customers', 0):,}</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- AUM Segments Analysis -->
        <div class="section">
            <h2>💰 AUM Segment Analysis</h2>
            <div class="grid">
        """
        
        # 添加AUM分群卡片
        for segment, metrics in aum_analysis.items():
            html += f"""
                <div class="card">
                    <h3>{segment} Group</h3>
                    <div class="metric">
                        <span class="metric-label">Customer Count</span>
                        <span class="metric-value">{metrics.get('customer_count', 0):,}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Average AUM</span>
                        <span class="metric-value">¥{metrics.get('avg_aum', 0):,.2f}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Total AUM</span>
                        <span class="metric-value">¥{metrics.get('total_aum', 0):,.2f}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Conversion Rate</span>
                        <span class="metric-value positive">{metrics.get('predicted_conversion_rate', 0):.1%}</span>
                        <div class="progress-bar">
                            <div class="progress-fill" style="width: {metrics.get('predicted_conversion_rate', 0)*100:.1f}%"></div>
                        </div>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Churn Risk</span>
                        <span class="metric-value warning">{metrics.get('predicted_churn_rate', 0):.1%}</span>
                        <div class="progress-bar">
                            <div class="progress-fill" style="width: {metrics.get('predicted_churn_rate', 0)*100:.1f}%; background: #e74c3c;"></div>
                        </div>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Avg Satisfaction</span>
                        <span class="metric-value">{metrics.get('avg_satisfaction', 0):.2f}/5.0</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Avg Sentiment</span>
                        <span class="metric-value">{metrics.get('avg_sentiment', 0):.3f}</span>
                    </div>
                </div>
            """
        
        html += """
            </div>
        </div>

        <!-- Customer Journey Analysis -->
        <div class="section">
            <h2>🛤️ Customer Journey</h2>
            <div class="grid">
        """
        
        # 添加客户旅程卡片
        stage_names = {
            'acquisition': '🎯 Acquisition',
            'activation': '⚡ Activation', 
            'engagement': '💬 Engagement',
            'conversion': '💰 Conversion',
            'retention': '🔄 Retention',
            'churn_risk': '⚠️ Churn Risk'
        }
        
        for stage, metrics in journey_analysis.items():
            stage_name = stage_names.get(stage, stage.title())
            html += f"""
                <div class="card">
                    <h3>{stage_name}</h3>
                    <div class="metric">
                        <span class="metric-label">Customer Count</span>
                        <span class="metric-value">{metrics.get('customer_count', 0):,}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Percentage</span>
                        <span class="metric-value">{metrics.get('percentage', 0):.1f}%</span>
                        <div class="progress-bar">
                            <div class="progress-fill" style="width: {metrics.get('percentage', 0):.1f}%"></div>
                        </div>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Avg AUM</span>
                        <span class="metric-value">¥{metrics.get('avg_aum', 0):,.2f}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Conversion Prob</span>
                        <span class="metric-value positive">{metrics.get('avg_conversion_probability', 0):.1%}</span>
                    </div>
                </div>
            """
        
        html += """
            </div>
        </div>

        <!-- Risk Analysis -->
        <div class="section">
            <h2>⚠️ Risk Analysis</h2>
            <div class="grid">
                <div class="card">
                    <h3>Overall Risk</h3>
        """
        
        # 风险指标
        total_aum_risk = risk_analysis.get('total_aum', 0)
        aum_at_risk = risk_analysis.get('aum_at_risk', 0)
        risk_percentage = risk_analysis.get('aum_risk_percentage', 0)
        
        html += f"""
                    <div class="metric">
                        <span class="metric-label">Total AUM</span>
                        <span class="metric-value">¥{total_aum_risk:,.2f}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">AUM at Risk</span>
                        <span class="metric-value negative">¥{aum_at_risk:,.2f}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Risk Percentage</span>
                        <span class="metric-value warning">{risk_percentage:.1f}%</span>
                        <div class="progress-bar">
                            <div class="progress-fill" style="width: {risk_percentage:.1f}%; background: #e74c3c;"></div>
                        </div>
                    </div>
                    <div class="metric">
                        <span class="metric-label">High Churn Risk</span>
                        <span class="metric-value warning">{risk_analysis.get('high_churn_risk_customers', 0):,} customers</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Low Satisfaction</span>
                        <span class="metric-value warning">{risk_analysis.get('low_satisfaction_customers', 0):,} customers</span>
                    </div>
                </div>
        """
        
        # AUM组风险分析
        aum_risk = risk_analysis.get('aum_group_risk_analysis', {})
        for group, metrics in aum_risk.items():
            html += f"""
                <div class="card">
                    <h3>{group} Group Risk</h3>
                    <div class="metric">
                        <span class="metric-label">Total Customers</span>
                        <span class="metric-value">{metrics.get('total_customers', 0):,}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">High Risk</span>
                        <span class="metric-value warning">{metrics.get('high_risk_customers', 0):,}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Risk Rate</span>
                        <span class="metric-value warning">{metrics.get('risk_rate', 0):.1%}</span>
                        <div class="progress-bar">
                            <div class="progress-fill" style="width: {metrics.get('risk_rate', 0)*100:.1f}%; background: #e74c3c;"></div>
                        </div>
                    </div>
                    <div class="metric">
                        <span class="metric-label">AUM at Risk</span>
                        <span class="metric-value negative">¥{metrics.get('aum_at_risk', 0):,.2f}</span>
                    </div>
                </div>
            """
        
        html += """
            </div>
        </div>

        <!-- Opportunities -->
        <div class="section">
            <h2>🚀 Growth Opportunities</h2>
            <div class="grid">
                <div class="card">
                    <h3>High-Value Opportunities</h3>
        """
        
        html += f"""
                    <div class="metric">
                        <span class="metric-label">High Potential Customers</span>
                        <span class="metric-value positive">{opp_analysis.get('high_conversion_potential_customers', 0):,}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">High Potential AUM</span>
                        <span class="metric-value positive">¥{opp_analysis.get('high_potential_aum', 0):,.2f}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Satisfied Customers</span>
                        <span class="metric-value positive">{opp_analysis.get('satisfied_customers', 0):,}</span>
                    </div>
                    <div class="metric">
                        <span class="metric-label">Engaged Customers</span>
                        <span class="metric-value positive">{opp_analysis.get('engaged_customers', 0):,}</span>
                    </div>
                </div>
                
                <div class="card">
                    <h3>Cross-sell Opportunities</h3>
        """
        
        # 交叉销售机会
        cross_sell = opp_analysis.get('cross_sell_opportunities', {})
        for opportunity, count in cross_sell.items():
            if opportunity == '1K_to_5W':
                label = "1K → 5W Upgrade"
            elif opportunity == '5W_to_20W':
                label = "5W → 20W Upgrade"
            else:
                label = opportunity
            
            html += f"""
                    <div class="metric">
                        <span class="metric-label">{label}</span>
                        <span class="metric-value positive">{count} customers</span>
                    </div>
            """
        
        html += """
                </div>
            </div>
        </div>

        <!-- Business Insights -->
        <div class="section">
            <h2>💡 Key Business Insights</h2>
            <div class="card">
        """
        
        # 添加业务洞察
        for insight in insights:
            html += f'<div class="insight-item">{insight}</div>'
        
        html += """
            </div>
        </div>

        <!-- Strategic Recommendations -->
        <div class="section">
            <h2>🎯 Strategic Recommendations</h2>
            <div class="card">
        """
        
        # 添加战略建议
        recommendations = opp_analysis.get('strategic_recommendations', [])
        for rec in recommendations:
            html += f'<div class="insight-item">{rec}</div>'
        
        html += """
            </div>
        </div>
        
        <div style="text-align: center; margin: 40px 0; color: #7f8c8d;">
            <p>📊 Generated by WeCom T+30 Analysis System</p>
            <p>🤖 Powered by AI-driven Customer Intelligence</p>
        </div>
    </div>

    <script>
        // Simple animations
        window.addEventListener('load', function() {
            const progressBars = document.querySelectorAll('.progress-fill');
            progressBars.forEach(bar => {
                const width = bar.style.width;
                bar.style.width = '0%';
                setTimeout(() => {
                    bar.style.width = width;
                }, 100);
            });
        });
    </script>
</body>
</html>
        """
        
        return html
    
    def generate_dashboard(self, output_file: str = 'visualization/dashboard.html'):
        """生成仪表板"""
        print("🎨 Generating simple dashboard...")
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # 生成HTML内容
        html_content = self.generate_html()
        
        # 写入文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ Dashboard generated: {output_file}")
        print(f"🌐 Open in browser: file://{os.path.abspath(output_file)}")

def main():
    """主函数"""
    print("🎨 Starting Simple Dashboard Generation...")
    
    # 创建仪表板
    dashboard = SimpleDashboard('analysis/t30_analysis_results.json')
    dashboard.generate_dashboard()
    
    print("\n🎉 Dashboard generation completed!")

if __name__ == "__main__":
    main()