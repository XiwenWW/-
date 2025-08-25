#!/usr/bin/env python3
"""
WeCom T+30 Customer Data Generator

Generates synthetic customer data for three AUM groups:
- 1K Group: 1,000-10,000 RMB AUM
- 5W Group: 50,000-500,000 RMB AUM  
- 20W Group: 200,000+ RMB AUM
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import json
import os

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

class WeCom对话生成器:
    """生成微信企业版对话内容的类"""
    
    def __init__(self):
        # 不同AUM组的对话模板
        self.conversation_templates = {
            '1K': {
                'questions': [
                    "请问这个理财产品的风险等级是多少？",
                    "我是新手，有什么适合的投资建议吗？",
                    "最近市场波动，我应该继续投资吗？",
                    "这个基金的历史收益怎么样？",
                    "我想了解一下定投计划",
                    "手续费是怎么收取的？",
                    "什么时候可以赎回？"
                ],
                'responses': [
                    "感谢您的咨询，这是低风险产品",
                    "建议您从稳健型产品开始",
                    "市场有波动是正常的，建议分散投资",
                    "该基金过去一年收益率约6%",
                    "定投可以降低风险，很适合新手",
                    "手续费透明，无隐藏费用",
                    "T+1工作日可赎回"
                ],
                'sentiment': ['neutral', 'positive', 'cautious']
            },
            '5W': {
                'questions': [
                    "能否推荐一些高收益的投资组合？",
                    "我想配置一些股票型基金",
                    "最新的市场分析报告在哪里查看？",
                    "有没有专属的投资顾问服务？",
                    "私募产品的准入门槛是多少？",
                    "港股通的投资机会如何？",
                    "能帮我分析一下资产配置吗？"
                ],
                'responses': [
                    "根据您的风险偏好，推荐以下组合",
                    "股票型基金目前表现良好",
                    "最新报告已发送到您的邮箱",
                    "您享有专属投资顾问服务",
                    "私募产品起投金额100万",
                    "港股通有不错的投资机会",
                    "为您定制专属资产配置方案"
                ],
                'sentiment': ['positive', 'confident', 'analytical']
            },
            '20W': {
                'questions': [
                    "有什么独家的投资机会吗？",
                    "我想参与Pre-IPO项目",
                    "能否安排与基金经理的面谈？",
                    "海外资产配置有什么建议？",
                    "私人银行服务包括哪些内容？",
                    "家族信托业务如何办理？",
                    "最新的另类投资产品有哪些？"
                ],
                'responses': [
                    "为您推荐独家投资机会",
                    "Pre-IPO项目需要详细评估",
                    "已为您安排基金经理面谈",
                    "海外配置可考虑美股、港股",
                    "私人银行提供全方位服务",
                    "家族信托需要详细沟通",
                    "另类投资包括房地产、艺术品等"
                ],
                'sentiment': ['premium', 'exclusive', 'sophisticated']
            }
        }
    
    def generate_conversation(self, aum_group, num_messages=5):
        """生成对话内容"""
        template = self.conversation_templates[aum_group]
        conversation = []
        
        for i in range(num_messages):
            if i % 2 == 0:  # Customer message
                message = {
                    'speaker': 'customer',
                    'content': random.choice(template['questions']),
                    'timestamp': datetime.now() - timedelta(days=random.randint(1, 30)),
                    'sentiment': random.choice(template['sentiment'])
                }
            else:  # Agent response
                message = {
                    'speaker': 'agent',
                    'content': random.choice(template['responses']),
                    'timestamp': datetime.now() - timedelta(days=random.randint(1, 30)),
                    'sentiment': 'professional'
                }
            conversation.append(message)
        
        return conversation

class CustomerDataGenerator:
    """客户数据生成器"""
    
    def __init__(self):
        self.conversation_generator = WeCom对话生成器()
        
        # Customer behavior patterns by AUM group
        self.behavior_patterns = {
            '1K': {
                'avg_aum': 5000,
                'std_aum': 2000,
                'min_aum': 1000,
                'max_aum': 10000,
                'engagement_level': 'low',
                'product_interest': ['货币基金', '定期理财', '稳健型基金'],
                'risk_tolerance': 'conservative',
                'interaction_frequency': 2.5,  # times per week
                'session_duration': 8,  # minutes
                'conversion_rate': 0.15
            },
            '5W': {
                'avg_aum': 150000,
                'std_aum': 100000,
                'min_aum': 50000,
                'max_aum': 500000,
                'engagement_level': 'medium',
                'product_interest': ['股票基金', '混合基金', '港股通', '私募基金'],
                'risk_tolerance': 'moderate',
                'interaction_frequency': 4.2,
                'session_duration': 15,
                'conversion_rate': 0.35
            },
            '20W': {
                'avg_aum': 800000,
                'std_aum': 500000,
                'min_aum': 200000,
                'max_aum': 5000000,
                'engagement_level': 'high',
                'product_interest': ['私募股权', 'Pre-IPO', '海外资产', '家族信托', '另类投资'],
                'risk_tolerance': 'aggressive',
                'interaction_frequency': 6.8,
                'session_duration': 25,
                'conversion_rate': 0.65
            }
        }
    
    def generate_customer_profile(self, customer_id, aum_group):
        """生成单个客户档案"""
        pattern = self.behavior_patterns[aum_group]
        
        # Generate AUM within group range
        aum = max(pattern['min_aum'], 
                 min(pattern['max_aum'], 
                     np.random.normal(pattern['avg_aum'], pattern['std_aum'])))
        
        # Generate customer demographics
        age = np.random.randint(25, 65)
        gender = random.choice(['M', 'F'])
        city_tier = random.choice(['T1', 'T2', 'T3']) if aum_group == '1K' else random.choice(['T1', 'T2'])
        
        # Generate behavior metrics
        days_since_registration = np.random.randint(30, 365)
        total_interactions = int(np.random.poisson(pattern['interaction_frequency'] * 4))  # monthly
        avg_session_duration = max(1, np.random.normal(pattern['session_duration'], 3))
        
        # Generate T+30 outcome
        will_convert = np.random.random() < pattern['conversion_rate']
        will_churn = np.random.random() < (0.1 if aum_group == '20W' else 0.2 if aum_group == '5W' else 0.3)
        
        # Generate conversation data
        conversations = self.conversation_generator.generate_conversation(
            aum_group, 
            num_messages=random.randint(3, 8)
        )
        
        return {
            'customer_id': customer_id,
            'aum_group': aum_group,
            'aum': round(aum, 2),
            'age': age,
            'gender': gender,
            'city_tier': city_tier,
            'days_since_registration': days_since_registration,
            'total_interactions': total_interactions,
            'avg_session_duration': round(avg_session_duration, 2),
            'risk_tolerance': pattern['risk_tolerance'],
            'engagement_level': pattern['engagement_level'],
            'product_interests': pattern['product_interest'],
            'will_convert_t30': will_convert,
            'will_churn_t30': will_churn,
            'conversations': conversations,
            'last_interaction_date': datetime.now() - timedelta(days=random.randint(1, 7)),
            'satisfaction_score': np.random.uniform(3.0, 5.0),
            'net_promoter_score': np.random.randint(-2, 3)  # -2 to 2 scale
        }
    
    def generate_dataset(self, num_customers_per_group=1000):
        """生成完整数据集"""
        customers = []
        
        customer_id = 1
        for aum_group in ['1K', '5W', '20W']:
            print(f"Generating {num_customers_per_group} customers for {aum_group} group...")
            
            for i in range(num_customers_per_group):
                customer = self.generate_customer_profile(f"CUST_{customer_id:06d}", aum_group)
                customers.append(customer)
                customer_id += 1
        
        return customers
    
    def save_dataset(self, customers, output_dir='./'):
        """保存数据集到文件"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Convert to DataFrame for main customer data
        customer_data = []
        conversation_data = []
        
        for customer in customers:
            # Extract main customer info
            customer_info = {k: v for k, v in customer.items() if k != 'conversations'}
            customer_info['product_interests'] = ','.join(customer_info['product_interests'])
            customer_data.append(customer_info)
            
            # Extract conversation data
            for conv in customer['conversations']:
                conv_record = conv.copy()
                conv_record['customer_id'] = customer['customer_id']
                conversation_data.append(conv_record)
        
        # Save as CSV files
        customers_df = pd.DataFrame(customer_data)
        conversations_df = pd.DataFrame(conversation_data)
        
        customers_df.to_csv(f'{output_dir}/customers.csv', index=False, encoding='utf-8')
        conversations_df.to_csv(f'{output_dir}/conversations.csv', index=False, encoding='utf-8')
        
        # Save full data as JSON for complex analysis
        with open(f'{output_dir}/customers_full.json', 'w', encoding='utf-8') as f:
            json.dump(customers, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"Dataset saved to {output_dir}")
        print(f"Generated {len(customers)} customers total")
        print(f"Generated {len(conversation_data)} conversation records")
        
        # Print summary statistics
        print("\n=== Dataset Summary ===")
        for group in ['1K', '5W', '20W']:
            group_customers = customers_df[customers_df['aum_group'] == group]
            print(f"\n{group} Group ({len(group_customers)} customers):")
            print(f"  Avg AUM: ¥{group_customers['aum'].mean():,.2f}")
            print(f"  Conversion Rate: {group_customers['will_convert_t30'].mean():.1%}")
            print(f"  Churn Rate: {group_customers['will_churn_t30'].mean():.1%}")
            print(f"  Avg Satisfaction: {group_customers['satisfaction_score'].mean():.2f}/5.0")

def main():
    """主函数"""
    print("🚀 Starting WeCom T+30 Customer Data Generation...")
    
    generator = CustomerDataGenerator()
    
    # Generate dataset
    customers = generator.generate_dataset(num_customers_per_group=1000)
    
    # Save to data directory
    output_dir = './data'
    generator.save_dataset(customers, output_dir)
    
    print("\n✅ Data generation completed!")
    print("📊 Files generated:")
    print("   - customers.csv: Main customer data")
    print("   - conversations.csv: Conversation records")
    print("   - customers_full.json: Complete dataset with nested data")

if __name__ == "__main__":
    main()