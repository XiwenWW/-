# WeCom T+30 Analysis System - API Documentation

## 📚 Core Module Documentation

### Data Generation Module (`data/simple_data_generator.py`)

#### `SimpleCustomerDataGenerator`

Main class for generating synthetic customer data across AUM segments.

##### Methods

**`__init__()`**
- Initializes the data generator with predefined behavior patterns
- Sets up conversation templates for different AUM groups
- Configures customer demographics and behavioral parameters

**`generate_customer_profile(customer_id: str, aum_group: str) -> Dict`**
- Generates a complete customer profile
- **Parameters:**
  - `customer_id`: Unique customer identifier
  - `aum_group`: AUM segment ('1K', '5W', '20W')
- **Returns:** Dictionary with customer data including:
  - Demographics (age, gender, city_tier)
  - Financial data (AUM, risk tolerance)
  - Behavioral metrics (interactions, satisfaction)
  - Conversation history

**`generate_dataset(num_customers_per_group: int = 1000) -> List[Dict]`**
- Creates a complete dataset across all AUM groups
- **Parameters:**
  - `num_customers_per_group`: Number of customers per AUM segment
- **Returns:** List of customer profiles

**`save_dataset(customers: List[Dict], output_dir: str = './data')`**
- Saves generated data to CSV and JSON formats
- Creates multiple output files for different use cases

#### Usage Example

```python
from data.simple_data_generator import SimpleCustomerDataGenerator

# Initialize generator
generator = SimpleCustomerDataGenerator()

# Generate dataset
customers = generator.generate_dataset(num_customers_per_group=500)

# Save to files
generator.save_dataset(customers, output_dir='./data')
```

---

### NLP Analysis Module (`models/nlp_sentiment_analyzer.py`)

#### `ChineseSentimentAnalyzer`

Sentiment analysis and intent recognition for Chinese conversations.

##### Methods

**`calculate_sentiment_score(text: str) -> Tuple[float, str]`**
- Analyzes sentiment of Chinese text
- **Parameters:**
  - `text`: Chinese text to analyze
- **Returns:** Tuple of (sentiment_score, sentiment_label)
  - `sentiment_score`: Float between -1 (negative) and 1 (positive)
  - `sentiment_label`: 'positive', 'negative', or 'neutral'

**`detect_intent(text: str) -> List[str]`**
- Identifies customer intents from text
- **Parameters:**
  - `text`: Customer message text
- **Returns:** List of detected intents
  - Possible intents: 'inquiry', 'complaint', 'purchase_intent', 'concern'

**`analyze_conversation(conversation: List[Dict]) -> Dict`**
- Analyzes complete customer conversation
- **Parameters:**
  - `conversation`: List of message dictionaries
- **Returns:** Comprehensive conversation analysis

#### `CustomerBehaviorPredictor`

Predictive modeling for customer behavior.

##### Methods

**`predict_conversion_probability(customer_data: Dict) -> float`**
- Predicts likelihood of customer conversion
- **Parameters:**
  - `customer_data`: Customer profile dictionary
- **Returns:** Conversion probability (0.0 to 1.0)

**`predict_churn_probability(customer_data: Dict) -> float`**
- Predicts likelihood of customer churn
- **Parameters:**
  - `customer_data`: Customer profile dictionary
- **Returns:** Churn probability (0.0 to 1.0)

**`generate_recommendations(customer_data: Dict) -> List[str]`**
- Generates actionable recommendations
- **Returns:** List of recommendation strings

#### Usage Example

```python
from models.nlp_sentiment_analyzer import ChineseSentimentAnalyzer

# Initialize analyzer
analyzer = ChineseSentimentAnalyzer()

# Analyze sentiment
score, sentiment = analyzer.calculate_sentiment_score("这个产品很好用")
# Returns: (0.8, 'positive')

# Detect intent
intents = analyzer.detect_intent("我想了解理财产品")
# Returns: ['inquiry']
```

---

### Analysis Pipeline Module (`analysis/t30_analysis_pipeline.py`)

#### `T30AnalysisPipeline`

Comprehensive customer analysis and business intelligence.

##### Methods

**`__init__(data_file: str)`**
- Initializes analysis pipeline with customer data
- **Parameters:**
  - `data_file`: Path to customer data JSON file

**`cohort_analysis() -> Dict`**
- Performs customer cohort analysis
- Groups customers by registration time
- **Returns:** Cohort metrics dictionary

**`aum_segment_analysis() -> Dict`**
- Analyzes performance by AUM segments
- **Returns:** Segment performance metrics

**`customer_journey_analysis() -> Dict`**
- Maps customer journey stages
- **Returns:** Journey stage analytics

**`risk_analysis() -> Dict`**
- Identifies at-risk customers and AUM
- **Returns:** Risk assessment metrics

**`opportunity_analysis() -> Dict`**
- Finds growth and cross-sell opportunities
- **Returns:** Opportunity metrics and recommendations

**`run_full_analysis() -> Dict`**
- Executes complete analysis pipeline
- **Returns:** Comprehensive analysis results

#### Usage Example

```python
from analysis.t30_analysis_pipeline import T30AnalysisPipeline

# Initialize pipeline
pipeline = T30AnalysisPipeline('data/customers_analyzed.json')

# Run full analysis
results = pipeline.run_full_analysis()

# Save results
pipeline.save_results('analysis/results.json')

# Print summary
pipeline.print_summary()
```

---

### Dashboard Module (`visualization/simple_dashboard.py`)

#### `SimpleDashboard`

Interactive HTML dashboard generator.

##### Methods

**`__init__(analysis_results_file: str)`**
- Initializes dashboard with analysis results
- **Parameters:**
  - `analysis_results_file`: Path to analysis results JSON

**`generate_html() -> str`**
- Generates complete HTML dashboard
- **Returns:** HTML string with embedded CSS and JavaScript

**`generate_dashboard(output_file: str = 'visualization/dashboard.html')`**
- Creates and saves interactive dashboard
- **Parameters:**
  - `output_file`: Output path for HTML file

#### Usage Example

```python
from visualization.simple_dashboard import SimpleDashboard

# Initialize dashboard
dashboard = SimpleDashboard('analysis/t30_analysis_results.json')

# Generate dashboard
dashboard.generate_dashboard()
# Creates visualization/dashboard.html
```

---

## 🔧 Configuration API

### Configuration Structure (`config/config.yaml`)

```yaml
# AUM Group Settings
aum_groups:
  "1K":
    min_aum: 1000
    max_aum: 10000
    base_conversion_rate: 0.15
  "5W":
    min_aum: 50000
    max_aum: 500000
    base_conversion_rate: 0.35
  "20W":
    min_aum: 200000
    max_aum: 5000000
    base_conversion_rate: 0.65

# Model Parameters
models:
  conversion:
    threshold: 0.5
    features: ["aum", "interactions", "sentiment"]
  churn:
    threshold: 0.4
    features: ["satisfaction", "sentiment", "engagement"]

# Alert Thresholds
alerts:
  high_churn_risk: 0.5
  low_satisfaction: 3.0
  negative_sentiment: -0.3
```

---

## 📊 Data Schema

### Customer Data Schema

```json
{
  "customer_id": "CUST_000001",
  "aum_group": "20W",
  "aum": 2500000.00,
  "age": 35,
  "gender": "M",
  "city_tier": "T1",
  "days_since_registration": 120,
  "total_interactions": 15,
  "avg_session_duration": 25.5,
  "risk_tolerance": "aggressive",
  "engagement_level": "high",
  "product_interests": ["私募股权", "Pre-IPO", "海外资产"],
  "will_convert_t30": true,
  "will_churn_t30": false,
  "satisfaction_score": 4.2,
  "net_promoter_score": 1,
  "predicted_conversion_prob": 0.756,
  "predicted_churn_prob": 0.102,
  "avg_sentiment": 0.125,
  "customer_state": "satisfied",
  "intents": ["purchase_intent", "inquiry"],
  "recommendations": ["提供私人银行服务", "推荐高端投资产品"]
}
```

### Conversation Data Schema

```json
{
  "customer_id": "CUST_000001",
  "speaker": "customer",
  "content": "我想了解一下Pre-IPO项目",
  "timestamp": "2025-08-25T09:15:30",
  "sentiment": "positive"
}
```

### Analysis Results Schema

```json
{
  "metadata": {
    "analysis_date": "2025-08-25T09:21:34",
    "total_customers_analyzed": 1500,
    "analysis_version": "1.0"
  },
  "aum_segment_analysis": {
    "20W": {
      "customer_count": 500,
      "total_aum": 1254881766.77,
      "avg_aum": 2509763.53,
      "predicted_conversion_rate": 0.776,
      "predicted_churn_rate": 0.102
    }
  },
  "risk_analysis": {
    "total_aum": 1392976063.35,
    "aum_at_risk": 0.00,
    "aum_risk_percentage": 0.0,
    "high_churn_risk_customers": 0
  },
  "opportunity_analysis": {
    "high_conversion_potential_customers": 500,
    "high_potential_aum": 1254881766.77,
    "cross_sell_opportunities": {
      "5W_to_20W": 107
    }
  }
}
```

---

## 🚀 Main Execution API

### `run_analysis.py`

Main orchestration script for the entire pipeline.

#### Functions

**`run_step(step_name: str, script_path: str, description: str) -> bool`**
- Executes a single pipeline step
- **Returns:** Success/failure boolean

**`check_dependencies() -> bool`**
- Validates required Python modules
- **Returns:** Dependency check result

**`main() -> int`**
- Orchestrates complete analysis pipeline
- **Returns:** Exit code (0 for success)

#### Usage

```bash
# Run complete pipeline
python3 run_analysis.py

# Pipeline steps executed:
# 1. Data Generation
# 2. NLP Analysis  
# 3. T+30 Analysis
# 4. Dashboard Generation
```

---

## 🔍 Analysis Functions

### Custom Analysis Examples

```python
# Find high-value opportunities
def find_opportunities(customers, min_aum=100000, min_conversion=0.6):
    return [c for c in customers 
            if c['aum'] > min_aum and 
               c.get('predicted_conversion_prob', 0) > min_conversion]

# Analyze sentiment by segment
def segment_sentiment(customers):
    by_group = defaultdict(list)
    for customer in customers:
        by_group[customer['aum_group']].append(
            customer.get('avg_sentiment', 0)
        )
    return {group: sum(sentiments)/len(sentiments) 
            for group, sentiments in by_group.items()}

# Risk assessment
def assess_risks(customers):
    high_risk = [c for c in customers 
                 if c.get('predicted_churn_prob', 0) > 0.5]
    total_aum = sum(c['aum'] for c in customers)
    at_risk_aum = sum(c['aum'] for c in high_risk)
    return {
        'customers_at_risk': len(high_risk),
        'aum_at_risk': at_risk_aum,
        'risk_percentage': at_risk_aum / total_aum * 100
    }
```

---

## 📈 Performance Metrics

### Execution Performance
- **Data Generation**: ~0.15s for 1,500 customers
- **NLP Analysis**: ~0.20s for sentiment analysis
- **T+30 Analysis**: ~0.05s for complete pipeline
- **Dashboard Generation**: ~0.02s for HTML creation

### Memory Usage
- **Customer Data**: ~3MB for 1,500 customers
- **Analysis Results**: ~5KB for summary metrics
- **Dashboard**: ~24KB HTML file

### Scalability
- **Linear Scaling**: O(n) with customer count
- **Memory Efficient**: Processes data in chunks
- **Configurable**: Adjustable batch sizes

---

*For more examples and advanced usage, see the `notebooks/analysis_demo.py` file.*