#!/usr/bin/env python3
"""
WeCom T+30 Interactive Dashboard

Creates interactive visualizations for customer analysis results
using HTML/CSS/JavaScript (no external dependencies)
"""

import json
import os
from datetime import datetime

class T30Dashboard:
    """T+30分析结果仪表板生成器"""
    
    def __init__(self, analysis_results_file: str):
        """初始化仪表板"""
        with open(analysis_results_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        
        self.colors = {
            '1K': '#3498db',    # 蓝色
            '5W': '#e74c3c',    # 红色
            '20W': '#f39c12',   # 橙色
            'positive': '#27ae60',  # 绿色
            'negative': '#e74c3c',  # 红色
            'neutral': '#95a5a6'    # 灰色
        }
    
    def generate_html_template(self) -> str:
        """生成HTML模板"""
        return """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WeCom T+30 Customer Analysis Dashboard</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }
        
        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .header p {
            font-size: 1.1rem;
            opacity: 0.9;
        }
        
        .dashboard-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .card {
            background: white;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.2);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 12px 40px rgba(0,0,0,0.15);
        }
        
        .card h3 {
            color: #2c3e50;
            margin-bottom: 15px;
            font-size: 1.3rem;
            border-bottom: 2px solid #ecf0f1;
            padding-bottom: 8px;
        }
        
        .metric {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin: 10px 0;
            padding: 8px 0;
            border-bottom: 1px solid #ecf0f1;
        }
        
        .metric:last-child {
            border-bottom: none;
        }
        
        .metric-label {
            font-weight: 500;
            color: #34495e;
        }
        
        .metric-value {
            font-weight: bold;
            color: #2c3e50;
        }
        
        .metric-value.positive {
            color: #27ae60;
        }
        
        .metric-value.negative {
            color: #e74c3c;
        }
        
        .metric-value.warning {
            color: #f39c12;
        }
        
        .progress-bar {
            width: 100%;
            height: 8px;
            background: #ecf0f1;
            border-radius: 4px;
            overflow: hidden;
            margin: 5px 0;
        }
        
        .progress-fill {
            height: 100%;
            border-radius: 4px;
            transition: width 0.5s ease;
        }
        
        .aum-group {
            display: flex;
            align-items: center;
            margin: 10px 0;
        }
        
        .aum-group-color {
            width: 20px;
            height: 20px;
            border-radius: 50%;
            margin-right: 10px;
        }
        
        .insight-list {
            list-style: none;
        }
        
        .insight-list li {
            padding: 8px 0;
            border-left: 3px solid #3498db;
            padding-left: 15px;
            margin: 8px 0;
            background: #f8f9fa;
            border-radius: 0 5px 5px 0;
        }
        
        .chart-container {
            margin: 20px 0;
            text-align: center;
        }
        
        .bar-chart {
            display: flex;
            align-items: end;
            justify-content: space-around;
            height: 200px;
            margin: 20px 0;
            border-bottom: 2px solid #ddd;
        }
        
        .bar {
            width: 60px;
            background: linear-gradient(to top, #3498db, #5dade2);
            border-radius: 4px 4px 0 0;
            display: flex;
            flex-direction: column;
            justify-content: end;
            align-items: center;
            color: white;
            font-weight: bold;
            padding: 5px;
            transition: all 0.3s ease;
        }
        
        .bar:hover {
            transform: scale(1.05);
            box-shadow: 0 4px 20px rgba(52, 152, 219, 0.4);
        }
        
        .bar-label {
            margin-top: 10px;
            font-size: 0.9rem;
            color: #2c3e50;
            font-weight: 500;
        }
        
        .risk-indicator {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 0.8rem;
            font-weight: bold;
            text-transform: uppercase;
        }
        
        .risk-low {
            background: #d5f4e6;
            color: #27ae60;
        }
        
        .risk-medium {
            background: #fef9e7;
            color: #f39c12;
        }
        
        .risk-high {
            background: #fadbd8;
            color: #e74c3c;
        }
        
        .tabs {
            display: flex;
            margin-bottom: 20px;
            background: white;
            border-radius: 8px;
            padding: 5px;
            box-shadow: 0 4px 16px rgba(0,0,0,0.1);
        }
        
        .tab {
            flex: 1;
            padding: 12px 20px;
            text-align: center;
            cursor: pointer;
            border-radius: 6px;
            transition: all 0.3s ease;
            font-weight: 500;
        }
        
        .tab.active {
            background: #3498db;
            color: white;
        }
        
        .tab:not(.active):hover {
            background: #ecf0f1;
        }
        
        .tab-content {
            display: none;
        }
        
        .tab-content.active {
            display: block;
        }
        
        @media (max-width: 768px) {
            .dashboard-grid {
                grid-template-columns: 1fr;
            }
            
            .header h1 {
                font-size: 2rem;
            }
            
            .bar-chart {
                height: 150px;
            }
            
            .bar {
                width: 40px;
            }
        }
        
        .loading {
            text-align: center;
            padding: 50px;
            color: #666;
        }
        
        .animation-fadeIn {
            animation: fadeIn 0.5s ease-in;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 WeCom T+30 Customer Analysis</h1>
            <p>Comprehensive customer intelligence dashboard for enterprise growth</p>
            <p style="font-size: 0.9rem; margin-top: 10px;">Generated on: {analysis_date}</p>
        </div>
        
        <div class="tabs">
            <div class="tab active" onclick="showTab('overview')">📊 Overview</div>
            <div class="tab" onclick="showTab('segments')">💰 AUM Segments</div>
            <div class="tab" onclick="showTab('journey')">🛤️ Customer Journey</div>
            <div class="tab" onclick="showTab('risk')">⚠️ Risk Analysis</div>
            <div class="tab" onclick="showTab('opportunities')">🚀 Opportunities</div>
        </div>
        
        <div id="overview" class="tab-content active">
            {overview_content}
        </div>
        
        <div id="segments" class="tab-content">
            {segments_content}
        </div>
        
        <div id="journey" class="tab-content">
            {journey_content}
        </div>
        
        <div id="risk" class="tab-content">
            {risk_content}
        </div>
        
        <div id="opportunities" class="tab-content">
            {opportunities_content}
        </div>
    </div>

    <script>
        function showTab(tabName) {
            // Hide all tab contents
            const contents = document.querySelectorAll('.tab-content');
            contents.forEach(content => {
                content.classList.remove('active');
            });
            
            // Remove active class from all tabs
            const tabs = document.querySelectorAll('.tab');
            tabs.forEach(tab => {
                tab.classList.remove('active');
            });
            
            // Show selected tab content
            document.getElementById(tabName).classList.add('active');
            
            // Add active class to clicked tab
            event.target.classList.add('active');
            
            // Add animation
            document.getElementById(tabName).classList.add('animation-fadeIn');
        }
        
        // Auto-update progress bars on load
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
        
        // Add hover effects to cards
        document.addEventListener('DOMContentLoaded', function() {
            const cards = document.querySelectorAll('.card');
            cards.forEach(card => {
                card.addEventListener('mouseenter', function() {
                    this.style.transform = 'translateY(-5px) scale(1.02)';
                });
                
                card.addEventListener('mouseleave', function() {
                    this.style.transform = 'translateY(0) scale(1)';
                });
            });
        });
    </script>
</body>
</html>
        """
    
    def generate_overview_content(self) -> str:
        """生成概览内容"""
        metadata = self.data.get('metadata', {})
        aum_analysis = self.data.get('aum_segment_analysis', {})
        
        total_customers = metadata.get('total_customers_analyzed', 0)
        total_aum = sum(segment.get('total_aum', 0) for segment in aum_analysis.values())
        
        # 计算总体转化率
        total_conversion = sum(
            segment.get('customer_count', 0) * segment.get('predicted_conversion_rate', 0)
            for segment in aum_analysis.values()
        )
        avg_conversion_rate = total_conversion / total_customers if total_customers > 0 else 0
        
        return f"""
        <div class="dashboard-grid">
            <div class="card">
                <h3>📊 Overall Metrics</h3>
                <div class="metric">
                    <span class="metric-label">Total Customers</span>
                    <span class="metric-value">{total_customers:,}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Total AUM</span>
                    <span class="metric-value">¥{total_aum:,.2f}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Avg Conversion Rate</span>
                    <span class="metric-value positive">{avg_conversion_rate:.1%}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Analysis Date</span>
                    <span class="metric-value">{metadata.get('analysis_date', 'N/A')[:10]}</span>
                </div>
            </div>
            
            <div class="card">
                <h3>💰 AUM Distribution</h3>
                {self._generate_aum_distribution_chart()}
            </div>
            
            <div class="card">
                <h3>🎯 Conversion Predictions</h3>
                {self._generate_conversion_chart()}
            </div>
            
            <div class="card">
                <h3>💡 Key Insights</h3>
                <ul class="insight-list">
                    {self._generate_insights_list()}
                </ul>
            </div>
        </div>
        """
    
    def generate_segments_content(self) -> str:
        """生成AUM分群内容"""
        aum_analysis = self.data.get('aum_segment_analysis', {})
        
        segments_html = ""
        for segment, metrics in aum_analysis.items():
            color = self.colors.get(segment, '#3498db')
            
            segments_html += f"""
            <div class="card">
                <h3>
                    <span class="aum-group-color" style="background-color: {color}"></span>
                    {segment} Group Analysis
                </h3>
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
                        <div class="progress-fill" style="width: {metrics.get('predicted_conversion_rate', 0)*100:.1f}%; background-color: {color};"></div>
                    </div>
                </div>
                <div class="metric">
                    <span class="metric-label">Churn Risk</span>
                    <span class="metric-value warning">{metrics.get('predicted_churn_rate', 0):.1%}</span>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {metrics.get('predicted_churn_rate', 0)*100:.1f}%; background-color: #e74c3c;"></div>
                    </div>
                </div>
                <div class="metric">
                    <span class="metric-label">Avg Satisfaction</span>
                    <span class="metric-value">{metrics.get('avg_satisfaction', 0):.2f}/5.0</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Avg Interactions</span>
                    <span class="metric-value">{metrics.get('avg_interactions', 0):.1f}</span>
                </div>
            </div>
            """
        
        return f'<div class="dashboard-grid">{segments_html}</div>'
    
    def generate_journey_content(self) -> str:
        """生成客户旅程内容"""
        journey_analysis = self.data.get('customer_journey_analysis', {})
        
        journey_html = ""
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
            customer_count = metrics.get('customer_count', 0)
            percentage = metrics.get('percentage', 0)
            
            # 根据阶段设置颜色
            if stage == 'churn_risk':
                color = '#e74c3c'
            elif stage == 'conversion':
                color = '#27ae60'
            elif stage in ['engagement', 'retention']:
                color = '#3498db'
            else:
                color = '#f39c12'
            
            journey_html += f"""
            <div class="card">
                <h3>{stage_name}</h3>
                <div class="metric">
                    <span class="metric-label">Customer Count</span>
                    <span class="metric-value">{customer_count:,}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Percentage</span>
                    <span class="metric-value">{percentage:.1f}%</span>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {percentage:.1f}%; background-color: {color};"></div>
                    </div>
                </div>
                <div class="metric">
                    <span class="metric-label">Avg AUM</span>
                    <span class="metric-value">¥{metrics.get('avg_aum', 0):,.2f}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Conversion Probability</span>
                    <span class="metric-value positive">{metrics.get('avg_conversion_probability', 0):.1%}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Churn Probability</span>
                    <span class="metric-value warning">{metrics.get('avg_churn_probability', 0):.1%}</span>
                </div>
            </div>
            """
        
        return f'<div class="dashboard-grid">{journey_html}</div>'
    
    def generate_risk_content(self) -> str:
        """生成风险分析内容"""
        risk_analysis = self.data.get('risk_analysis', {})
        aum_risk = risk_analysis.get('aum_group_risk_analysis', {})
        
        # 总体风险指标
        total_aum = risk_analysis.get('total_aum', 0)
        aum_at_risk = risk_analysis.get('aum_at_risk', 0)
        risk_percentage = risk_analysis.get('aum_risk_percentage', 0)
        
        # 风险等级
        if risk_percentage < 5:
            risk_level = "Low"
            risk_class = "risk-low"
        elif risk_percentage < 15:
            risk_level = "Medium"
            risk_class = "risk-medium"
        else:
            risk_level = "High"
            risk_class = "risk-high"
        
        # 按AUM组的风险分析
        aum_risk_html = ""
        for group, metrics in aum_risk.items():
            color = self.colors.get(group, '#3498db')
            
            aum_risk_html += f"""
            <div class="card">
                <h3>
                    <span class="aum-group-color" style="background-color: {color}"></span>
                    {group} Group Risk
                </h3>
                <div class="metric">
                    <span class="metric-label">Total Customers</span>
                    <span class="metric-value">{metrics.get('total_customers', 0):,}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">High Risk Customers</span>
                    <span class="metric-value warning">{metrics.get('high_risk_customers', 0):,}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Risk Rate</span>
                    <span class="metric-value warning">{metrics.get('risk_rate', 0):.1%}</span>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {metrics.get('risk_rate', 0)*100:.1f}%; background-color: #e74c3c;"></div>
                    </div>
                </div>
                <div class="metric">
                    <span class="metric-label">AUM at Risk</span>
                    <span class="metric-value negative">¥{metrics.get('aum_at_risk', 0):,.2f}</span>
                </div>
            </div>
            """
        
        return f"""
        <div class="dashboard-grid">
            <div class="card">
                <h3>⚠️ Overall Risk Assessment</h3>
                <div class="metric">
                    <span class="metric-label">Risk Level</span>
                    <span class="risk-indicator {risk_class}">{risk_level}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Total AUM</span>
                    <span class="metric-value">¥{total_aum:,.2f}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">AUM at Risk</span>
                    <span class="metric-value negative">¥{aum_at_risk:,.2f}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Risk Percentage</span>
                    <span class="metric-value warning">{risk_percentage:.1f}%</span>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {risk_percentage:.1f}%; background-color: #e74c3c;"></div>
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
            {aum_risk_html}
        </div>
        """
    
    def generate_opportunities_content(self) -> str:
        """生成机会分析内容"""
        opp_analysis = self.data.get('opportunity_analysis', {})
        
        return f"""
        <div class="dashboard-grid">
            <div class="card">
                <h3>🚀 Growth Opportunities</h3>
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
                <div class="metric">
                    <span class="metric-label">Positive Sentiment</span>
                    <span class="metric-value positive">{opp_analysis.get('positive_sentiment_customers', 0):,}</span>
                </div>
            </div>
            
            <div class="card">
                <h3>📈 Cross-sell Opportunities</h3>
                {self._generate_cross_sell_content()}
            </div>
            
            <div class="card">
                <h3>🎯 Strategic Recommendations</h3>
                <ul class="insight-list">
                    {self._generate_recommendations_list()}
                </ul>
            </div>
        </div>
        """
    
    def _generate_aum_distribution_chart(self) -> str:
        """生成AUM分布图表"""
        aum_analysis = self.data.get('aum_segment_analysis', {})
        
        chart_html = '<div class="bar-chart">'
        for segment, metrics in aum_analysis.items():
            customer_count = metrics.get('customer_count', 0)
            height = min(180, customer_count / 10)  # Scale height
            color = self.colors.get(segment, '#3498db')
            
            chart_html += f"""
            <div style="display: flex; flex-direction: column; align-items: center;">
                <div class="bar" style="height: {height}px; background: {color};">
                    {customer_count}
                </div>
                <div class="bar-label">{segment}</div>
            </div>
            """
        
        chart_html += '</div>'
        return chart_html
    
    def _generate_conversion_chart(self) -> str:
        """生成转化率图表"""
        aum_analysis = self.data.get('aum_segment_analysis', {})
        
        chart_html = '<div class="bar-chart">'
        for segment, metrics in aum_analysis.items():
            conversion_rate = metrics.get('predicted_conversion_rate', 0)
            height = conversion_rate * 200  # Scale to 200px max
            color = self.colors.get(segment, '#3498db')
            
            chart_html += f"""
            <div style="display: flex; flex-direction: column; align-items: center;">
                <div class="bar" style="height: {height}px; background: {color};">
                    {conversion_rate:.1%}
                </div>
                <div class="bar-label">{segment}</div>
            </div>
            """
        
        chart_html += '</div>'
        return chart_html
    
    def _generate_insights_list(self) -> str:
        """生成洞察列表"""
        insights = self.data.get('business_insights', [])
        return '\n'.join(f'<li>{insight}</li>' for insight in insights)
    
    def _generate_cross_sell_content(self) -> str:
        """生成交叉销售内容"""
        cross_sell = self.data.get('opportunity_analysis', {}).get('cross_sell_opportunities', {})
        
        content = ""
        for opportunity, count in cross_sell.items():
            if opportunity == '1K_to_5W':
                label = "1K → 5W Upgrade"
                color = "#3498db"
            elif opportunity == '5W_to_20W':
                label = "5W → 20W Upgrade"
                color = "#e74c3c"
            else:
                label = opportunity
                color = "#95a5a6"
            
            content += f"""
            <div class="metric">
                <span class="metric-label">{label}</span>
                <span class="metric-value positive">{count} customers</span>
            </div>
            """
        
        return content
    
    def _generate_recommendations_list(self) -> str:
        """生成建议列表"""
        recommendations = self.data.get('opportunity_analysis', {}).get('strategic_recommendations', [])
        return '\n'.join(f'<li>{rec}</li>' for rec in recommendations)
    
    def generate_dashboard(self, output_file: str = 'visualization/dashboard.html'):
        """生成完整仪表板"""
        print("🎨 Generating interactive dashboard...")
        
        # 获取分析日期
        analysis_date = self.data.get('metadata', {}).get('analysis_date', 'Unknown')[:19]
        
        # 生成各部分内容
        overview_content = self.generate_overview_content()
        segments_content = self.generate_segments_content()
        journey_content = self.generate_journey_content()
        risk_content = self.generate_risk_content()
        opportunities_content = self.generate_opportunities_content()
        
        # 替换模板变量
        html_template = self.generate_html_template()
        html_content = html_template.format(
            analysis_date=analysis_date,
            overview_content=overview_content,
            segments_content=segments_content,
            journey_content=journey_content,
            risk_content=risk_content,
            opportunities_content=opportunities_content
        )
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # 写入文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ Dashboard generated successfully: {output_file}")
        print(f"🌐 Open in browser: file://{os.path.abspath(output_file)}")

def main():
    """主函数"""
    print("🎨 Starting Dashboard Generation...")
    
    # 创建仪表板
    dashboard = T30Dashboard('analysis/t30_analysis_results.json')
    dashboard.generate_dashboard()
    
    print("\n🎉 Dashboard generation completed!")

if __name__ == "__main__":
    main()