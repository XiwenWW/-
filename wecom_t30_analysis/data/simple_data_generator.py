#!/usr/bin/env python3
"""
Simplified WeCom T+30 Customer Data Generator
Using only standard library modules
"""

import json
import random
import csv
from datetime import datetime, timedelta

# Set random seed for reproducibility
random.seed(42)

class SimpleCustomerDataGenerator:
    """简化的客户数据生成器 - 仅使用标准库"""
    
    def __init__(self):
        # Customer behavior patterns by AUM group
        self.behavior_patterns = {
            '1K': {
                'avg_aum': 5000,
                'min_aum': 1000,
                'max_aum': 10000,
                'engagement_level': 'low',
                'product_interest': ['货币基金', '定期理财', '稳健型基金'],
                'risk_tolerance': 'conservative',
                'interaction_frequency': 2.5,
                'session_duration': 8,
                'conversion_rate': 0.15,
                'churn_rate': 0.30
            },
            '5W': {
                'avg_aum': 150000,
                'min_aum': 50000,
                'max_aum': 500000,
                'engagement_level': 'medium',
                'product_interest': ['股票基金', '混合基金', '港股通', '私募基金'],
                'risk_tolerance': 'moderate',
                'interaction_frequency': 4.2,
                'session_duration': 15,
                'conversion_rate': 0.35,
                'churn_rate': 0.20
            },
            '20W': {
                'avg_aum': 800000,
                'min_aum': 200000,
                'max_aum': 5000000,
                'engagement_level': 'high',
                'product_interest': ['私募股权', 'Pre-IPO', '海外资产', '家族信托', '另类投资'],
                'risk_tolerance': 'aggressive',
                'interaction_frequency': 6.8,
                'session_duration': 25,
                'conversion_rate': 0.65,
                'churn_rate': 0.10
            }
        }
        
        # Conversation templates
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
                ]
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
                ]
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
                ]
            }
        }
    
    def normal_random(self, mean, std):
        """简单的正态分布近似"""
        u1 = random.random()
        u2 = random.random()
        z = (-2 * (u1 if u1 > 0 else 0.001)).__log__() ** 0.5 * (2 * 3.14159 * u2).__cos__()
        return mean + std * z
    
    def generate_aum(self, aum_group):
        """生成AUM值"""
        pattern = self.behavior_patterns[aum_group]
        aum = random.uniform(pattern['min_aum'], pattern['max_aum'])
        return round(aum, 2)
    
    def generate_conversation(self, aum_group, num_messages=5):
        """生成对话内容"""
        template = self.conversation_templates[aum_group]
        conversation = []
        
        base_time = datetime.now() - timedelta(days=random.randint(1, 30))
        
        for i in range(num_messages):
            if i % 2 == 0:  # Customer message
                message = {
                    'speaker': 'customer',
                    'content': random.choice(template['questions']),
                    'timestamp': (base_time + timedelta(minutes=i*5)).isoformat(),
                    'sentiment': random.choice(['neutral', 'positive', 'cautious'])
                }
            else:  # Agent response
                message = {
                    'speaker': 'agent',
                    'content': random.choice(template['responses']),
                    'timestamp': (base_time + timedelta(minutes=i*5)).isoformat(),
                    'sentiment': 'professional'
                }
            conversation.append(message)
        
        return conversation
    
    def generate_customer_profile(self, customer_id, aum_group):
        """生成单个客户档案"""
        pattern = self.behavior_patterns[aum_group]
        
        # Generate customer data
        aum = self.generate_aum(aum_group)
        age = random.randint(25, 65)
        gender = random.choice(['M', 'F'])
        city_tier = random.choice(['T1', 'T2', 'T3']) if aum_group == '1K' else random.choice(['T1', 'T2'])
        
        # Generate behavior metrics
        days_since_registration = random.randint(30, 365)
        total_interactions = max(1, int(pattern['interaction_frequency'] * 4 + random.randint(-5, 5)))
        avg_session_duration = max(1, pattern['session_duration'] + random.randint(-3, 3))
        
        # Generate T+30 outcomes
        will_convert = random.random() < pattern['conversion_rate']
        will_churn = random.random() < pattern['churn_rate']
        
        # Generate conversation data
        conversations = self.generate_conversation(aum_group, random.randint(3, 8))
        
        # Generate satisfaction scores
        satisfaction_score = round(random.uniform(3.0, 5.0), 2)
        net_promoter_score = random.randint(-2, 2)
        
        return {
            'customer_id': customer_id,
            'aum_group': aum_group,
            'aum': aum,
            'age': age,
            'gender': gender,
            'city_tier': city_tier,
            'days_since_registration': days_since_registration,
            'total_interactions': total_interactions,
            'avg_session_duration': avg_session_duration,
            'risk_tolerance': pattern['risk_tolerance'],
            'engagement_level': pattern['engagement_level'],
            'product_interests': ','.join(pattern['product_interest']),
            'will_convert_t30': will_convert,
            'will_churn_t30': will_churn,
            'conversations': conversations,
            'last_interaction_date': (datetime.now() - timedelta(days=random.randint(1, 7))).isoformat(),
            'satisfaction_score': satisfaction_score,
            'net_promoter_score': net_promoter_score
        }
    
    def generate_dataset(self, num_customers_per_group=1000):
        """生成完整数据集"""
        customers = []
        
        customer_id = 1
        for aum_group in ['1K', '5W', '20W']:
            print(f"Generating {num_customers_per_group} customers for {aum_group} group...")
            
            for i in range(num_customers_per_group):
                if i % 200 == 0:
                    print(f"  Progress: {i}/{num_customers_per_group}")
                
                customer = self.generate_customer_profile(f"CUST_{customer_id:06d}", aum_group)
                customers.append(customer)
                customer_id += 1
        
        return customers
    
    def save_to_csv(self, customers, filename):
        """保存客户数据为CSV文件"""
        fieldnames = [
            'customer_id', 'aum_group', 'aum', 'age', 'gender', 'city_tier',
            'days_since_registration', 'total_interactions', 'avg_session_duration',
            'risk_tolerance', 'engagement_level', 'product_interests',
            'will_convert_t30', 'will_churn_t30', 'last_interaction_date',
            'satisfaction_score', 'net_promoter_score'
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for customer in customers:
                row = {k: v for k, v in customer.items() if k in fieldnames}
                writer.writerow(row)
    
    def save_conversations_to_csv(self, customers, filename):
        """保存对话数据为CSV文件"""
        fieldnames = ['customer_id', 'speaker', 'content', 'timestamp', 'sentiment']
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for customer in customers:
                for conv in customer['conversations']:
                    row = conv.copy()
                    row['customer_id'] = customer['customer_id']
                    writer.writerow(row)
    
    def save_dataset(self, customers, output_dir='./data'):
        """保存完整数据集"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        # Save as CSV files
        self.save_to_csv(customers, f'{output_dir}/customers.csv')
        self.save_conversations_to_csv(customers, f'{output_dir}/conversations.csv')
        
        # Save full data as JSON
        with open(f'{output_dir}/customers_full.json', 'w', encoding='utf-8') as f:
            json.dump(customers, f, ensure_ascii=False, indent=2)
        
        print(f"\nDataset saved to {output_dir}")
        print(f"Generated {len(customers)} customers total")
        
        # Print summary statistics
        print("\n=== Dataset Summary ===")
        stats = {}
        for group in ['1K', '5W', '20W']:
            group_customers = [c for c in customers if c['aum_group'] == group]
            stats[group] = {
                'count': len(group_customers),
                'avg_aum': sum(c['aum'] for c in group_customers) / len(group_customers),
                'conversion_rate': sum(c['will_convert_t30'] for c in group_customers) / len(group_customers),
                'churn_rate': sum(c['will_churn_t30'] for c in group_customers) / len(group_customers),
                'avg_satisfaction': sum(c['satisfaction_score'] for c in group_customers) / len(group_customers)
            }
            
            print(f"\n{group} Group ({stats[group]['count']} customers):")
            print(f"  Avg AUM: ¥{stats[group]['avg_aum']:,.2f}")
            print(f"  Conversion Rate: {stats[group]['conversion_rate']:.1%}")
            print(f"  Churn Rate: {stats[group]['churn_rate']:.1%}")
            print(f"  Avg Satisfaction: {stats[group]['avg_satisfaction']:.2f}/5.0")

def main():
    """主函数"""
    print("🚀 Starting WeCom T+30 Customer Data Generation...")
    
    generator = SimpleCustomerDataGenerator()
    
    # Generate dataset (smaller size for demo)
    customers = generator.generate_dataset(num_customers_per_group=500)
    
    # Save to data directory
    generator.save_dataset(customers)
    
    print("\n✅ Data generation completed!")
    print("📊 Files generated:")
    print("   - data/customers.csv: Main customer data")
    print("   - data/conversations.csv: Conversation records")
    print("   - data/customers_full.json: Complete dataset with nested data")

if __name__ == "__main__":
    main()