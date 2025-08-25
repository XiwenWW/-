#!/usr/bin/env python3
"""
WeCom T+30 NLP Sentiment Analyzer

Implements sentiment analysis and intent recognition for customer conversations
using rule-based and statistical approaches (no external ML dependencies)
"""

import json
import re
import csv
from collections import defaultdict, Counter
from typing import List, Dict, Tuple

class ChineseSentimentAnalyzer:
    """中文情感分析器"""
    
    def __init__(self):
        # 正面情感词典
        self.positive_words = {
            '好', '很好', '不错', '满意', '优秀', '完美', '棒', '赞', '喜欢', '爱',
            '高兴', '开心', '兴奋', '激动', '惊喜', '感谢', '谢谢', '推荐', '信任',
            '专业', '优质', '可靠', '稳定', '安全', '透明', '便民', '快速', '及时'
        }
        
        # 负面情感词典
        self.negative_words = {
            '不好', '差', '糟糕', '失望', '不满', '讨厌', '恨', '烦', '担心', '忧虑',
            '害怕', '恐惧', '焦虑', '紧张', '困惑', '疑惑', '怀疑', '不信任', '风险',
            '损失', '亏损', '问题', '麻烦', '复杂', '困难', '慢', '延迟', '不便'
        }
        
        # 中性词典
        self.neutral_words = {
            '了解', '咨询', '询问', '想知道', '请问', '如何', '怎么', '什么', '哪里',
            '何时', '多少', '建议', '推荐', '分析', '比较', '考虑', '选择', '决定'
        }
        
        # 金融专业词典
        self.financial_keywords = {
            '投资': 0.1, '理财': 0.1, '基金': 0.0, '股票': 0.2, '债券': -0.1,
            '收益': 0.3, '亏损': -0.8, '风险': -0.4, '稳健': 0.2, '激进': 0.1,
            '保守': -0.1, '分散': 0.1, '配置': 0.0, '赎回': -0.2, '申购': 0.1
        }
        
        # 意图模式
        self.intent_patterns = {
            'inquiry': [
                r'请问.*\?', r'想了解.*', r'.*怎么样\?', r'.*如何\?',
                r'什么.*', r'哪.*', r'.*在哪.*', r'.*多少.*'
            ],
            'complaint': [
                r'.*不好.*', r'.*问题.*', r'.*麻烦.*', r'.*不满.*',
                r'.*投诉.*', r'.*抱怨.*'
            ],
            'purchase_intent': [
                r'.*想买.*', r'.*购买.*', r'.*申购.*', r'.*投资.*',
                r'.*配置.*', r'.*建议.*'
            ],
            'concern': [
                r'.*担心.*', r'.*风险.*', r'.*安全.*', r'.*保障.*',
                r'.*会不会.*', r'.*是否.*'
            ]
        }
    
    def preprocess_text(self, text: str) -> str:
        """文本预处理"""
        # 移除特殊字符，保留中文、英文、数字
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', '', text)
        return text.lower()
    
    def calculate_sentiment_score(self, text: str) -> Tuple[float, str]:
        """计算情感分数"""
        processed_text = self.preprocess_text(text)
        
        positive_count = sum(1 for word in self.positive_words if word in processed_text)
        negative_count = sum(1 for word in self.negative_words if word in processed_text)
        
        # 金融关键词加权
        financial_score = sum(score for word, score in self.financial_keywords.items() if word in processed_text)
        
        # 计算总分
        total_score = positive_count - negative_count + financial_score
        
        # 归一化到 [-1, 1]
        normalized_score = max(-1, min(1, total_score / 5))
        
        # 分类
        if normalized_score > 0.2:
            sentiment = 'positive'
        elif normalized_score < -0.2:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        return normalized_score, sentiment
    
    def detect_intent(self, text: str) -> List[str]:
        """检测用户意图"""
        intents = []
        
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    intents.append(intent)
                    break
        
        return intents if intents else ['general']
    
    def analyze_conversation(self, conversation: List[Dict]) -> Dict:
        """分析完整对话"""
        customer_messages = [msg for msg in conversation if msg['speaker'] == 'customer']
        agent_messages = [msg for msg in conversation if msg['speaker'] == 'agent']
        
        if not customer_messages:
            return {'error': 'No customer messages found'}
        
        # 分析客户消息
        customer_sentiments = []
        customer_intents = []
        
        for msg in customer_messages:
            score, sentiment = self.calculate_sentiment_score(msg['content'])
            intents = self.detect_intent(msg['content'])
            
            customer_sentiments.append({
                'content': msg['content'],
                'sentiment_score': score,
                'sentiment': sentiment,
                'intents': intents
            })
            customer_intents.extend(intents)
        
        # 计算总体指标
        avg_sentiment = sum(s['sentiment_score'] for s in customer_sentiments) / len(customer_sentiments)
        
        intent_distribution = dict(Counter(customer_intents))
        
        # 判断客户状态
        if avg_sentiment > 0.3:
            customer_state = 'satisfied'
        elif avg_sentiment < -0.3:
            customer_state = 'dissatisfied'
        elif 'concern' in intent_distribution:
            customer_state = 'concerned'
        elif 'purchase_intent' in intent_distribution:
            customer_state = 'interested'
        else:
            customer_state = 'neutral'
        
        return {
            'customer_messages_count': len(customer_messages),
            'agent_messages_count': len(agent_messages),
            'avg_sentiment_score': round(avg_sentiment, 3),
            'customer_state': customer_state,
            'intent_distribution': intent_distribution,
            'detailed_analysis': customer_sentiments
        }

class CustomerBehaviorPredictor:
    """客户行为预测器"""
    
    def __init__(self):
        # 基于规则的预测模型
        self.conversion_rules = {
            'high_aum_positive': {'weight': 0.7, 'condition': lambda c: c['aum_group'] == '20W' and c.get('avg_sentiment', 0) > 0.2},
            'medium_aum_interested': {'weight': 0.5, 'condition': lambda c: c['aum_group'] == '5W' and 'purchase_intent' in c.get('intents', [])},
            'high_engagement': {'weight': 0.4, 'condition': lambda c: c.get('total_interactions', 0) > 10},
            'satisfied_customer': {'weight': 0.3, 'condition': lambda c: c.get('satisfaction_score', 0) > 4.0},
            'long_tenure': {'weight': 0.2, 'condition': lambda c: c.get('days_since_registration', 0) > 180}
        }
        
        self.churn_rules = {
            'low_satisfaction': {'weight': 0.6, 'condition': lambda c: c.get('satisfaction_score', 0) < 3.0},
            'negative_sentiment': {'weight': 0.5, 'condition': lambda c: c.get('avg_sentiment', 0) < -0.3},
            'low_engagement': {'weight': 0.4, 'condition': lambda c: c.get('total_interactions', 0) < 3},
            'complaints': {'weight': 0.3, 'condition': lambda c: 'complaint' in c.get('intents', [])},
            'recent_registration': {'weight': 0.2, 'condition': lambda c: c.get('days_since_registration', 0) < 60}
        }
    
    def predict_conversion_probability(self, customer_data: Dict) -> float:
        """预测转化概率"""
        total_score = 0
        max_possible_score = sum(rule['weight'] for rule in self.conversion_rules.values())
        
        for rule_name, rule in self.conversion_rules.items():
            if rule['condition'](customer_data):
                total_score += rule['weight']
        
        # 基础转化率（根据AUM组）
        base_rates = {'1K': 0.15, '5W': 0.35, '20W': 0.65}
        base_rate = base_rates.get(customer_data.get('aum_group', '1K'), 0.15)
        
        # 规则调整
        rule_adjustment = (total_score / max_possible_score) * 0.4  # 最多调整40%
        
        final_probability = min(0.95, max(0.05, base_rate + rule_adjustment))
        return round(final_probability, 3)
    
    def predict_churn_probability(self, customer_data: Dict) -> float:
        """预测流失概率"""
        total_score = 0
        max_possible_score = sum(rule['weight'] for rule in self.churn_rules.values())
        
        for rule_name, rule in self.churn_rules.items():
            if rule['condition'](customer_data):
                total_score += rule['weight']
        
        # 基础流失率（根据AUM组）
        base_rates = {'1K': 0.30, '5W': 0.20, '20W': 0.10}
        base_rate = base_rates.get(customer_data.get('aum_group', '1K'), 0.30)
        
        # 规则调整
        rule_adjustment = (total_score / max_possible_score) * 0.3  # 最多调整30%
        
        final_probability = min(0.95, max(0.05, base_rate + rule_adjustment))
        return round(final_probability, 3)
    
    def generate_recommendations(self, customer_data: Dict) -> List[str]:
        """生成客户建议"""
        recommendations = []
        
        # 基于AUM组的建议
        aum_group = customer_data.get('aum_group', '1K')
        if aum_group == '1K':
            recommendations.append("推荐稳健型理财产品")
            recommendations.append("提供投资入门教育")
        elif aum_group == '5W':
            recommendations.append("配置多元化投资组合")
            recommendations.append("安排专业投资顾问")
        else:  # 20W
            recommendations.append("提供私人银行服务")
            recommendations.append("推荐高端投资产品")
        
        # 基于情感状态的建议
        if customer_data.get('avg_sentiment', 0) < -0.2:
            recommendations.append("安排客户关怀回访")
            recommendations.append("了解具体问题并解决")
        
        # 基于意图的建议
        intents = customer_data.get('intents', [])
        if 'concern' in intents:
            recommendations.append("提供风险教育材料")
            recommendations.append("安排风险评估")
        if 'purchase_intent' in intents:
            recommendations.append("及时跟进购买意向")
            recommendations.append("提供个性化产品推荐")
        
        return recommendations

def analyze_customer_data(data_file: str, output_file: str):
    """分析客户数据并生成预测结果"""
    sentiment_analyzer = ChineseSentimentAnalyzer()
    behavior_predictor = CustomerBehaviorPredictor()
    
    # 读取客户数据
    with open(data_file, 'r', encoding='utf-8') as f:
        customers = json.load(f)
    
    print(f"Analyzing {len(customers)} customers...")
    
    analyzed_customers = []
    
    for i, customer in enumerate(customers):
        if i % 200 == 0:
            print(f"Progress: {i}/{len(customers)}")
        
        # 分析对话
        if 'conversations' in customer and customer['conversations']:
            conv_analysis = sentiment_analyzer.analyze_conversation(customer['conversations'])
            
            # 合并分析结果
            enhanced_customer = customer.copy()
            enhanced_customer.update({
                'avg_sentiment': conv_analysis.get('avg_sentiment_score', 0),
                'customer_state': conv_analysis.get('customer_state', 'neutral'),
                'intents': list(conv_analysis.get('intent_distribution', {}).keys())
            })
        else:
            enhanced_customer = customer.copy()
            enhanced_customer.update({
                'avg_sentiment': 0,
                'customer_state': 'neutral',
                'intents': []
            })
        
        # 预测转化和流失概率
        conversion_prob = behavior_predictor.predict_conversion_probability(enhanced_customer)
        churn_prob = behavior_predictor.predict_churn_probability(enhanced_customer)
        
        # 生成建议
        recommendations = behavior_predictor.generate_recommendations(enhanced_customer)
        
        # 添加预测结果
        enhanced_customer.update({
            'predicted_conversion_prob': conversion_prob,
            'predicted_churn_prob': churn_prob,
            'recommendations': recommendations
        })
        
        analyzed_customers.append(enhanced_customer)
    
    # 保存分析结果
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(analyzed_customers, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\nAnalysis completed! Results saved to {output_file}")
    
    # 打印统计摘要
    print("\n=== Analysis Summary ===")
    for group in ['1K', '5W', '20W']:
        group_customers = [c for c in analyzed_customers if c['aum_group'] == group]
        if group_customers:
            avg_conversion = sum(c['predicted_conversion_prob'] for c in group_customers) / len(group_customers)
            avg_churn = sum(c['predicted_churn_prob'] for c in group_customers) / len(group_customers)
            avg_sentiment = sum(c['avg_sentiment'] for c in group_customers) / len(group_customers)
            
            print(f"\n{group} Group:")
            print(f"  Predicted Conversion Rate: {avg_conversion:.1%}")
            print(f"  Predicted Churn Rate: {avg_churn:.1%}")
            print(f"  Avg Sentiment Score: {avg_sentiment:.3f}")

def main():
    """主函数"""
    print("🤖 Starting NLP Analysis for WeCom T+30 Customers...")
    
    # 分析客户数据
    analyze_customer_data(
        'data/customers_full.json',
        'data/customers_analyzed.json'
    )
    
    print("\n✅ NLP Analysis completed!")

if __name__ == "__main__":
    main()