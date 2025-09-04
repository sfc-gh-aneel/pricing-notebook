# 🏢 Snowflake Pricing Estimation Framework

A comprehensive suite of notebooks and tools for estimating Snowflake costs across all services, designed for sales teams, prospects, and solution architects.

## 📋 **Overview**

This framework provides accurate cost estimation for:
- ⚡ **Core Services** (Virtual Warehouses, Storage)
- 🤖 **AI Services** (Cortex AI, ML Functions, Search)
- 🐳 **Container Services** (Snowpark Container Services)
- 📊 **Data Services** (Pipes, Tasks, Streams, etc.)

## 🚀 **Quick Start**

### 1. **Initial Setup**
```sql
-- Run the setup script first
@00_setup_requirements.sql
```

### 2. **Choose Your Use Case**
- **Core Pricing**: `01_core_pricing_notebook.ipynb` - Virtual Warehouses & Storage
- **AI Services**: `02_ai_services_pricing_notebook.ipynb` - Cortex AI & ML Functions  
- **Containers**: `03_containers_pricing_notebook.ipynb` - Snowpark Container Services

### 3. **Configure & Calculate**
- Follow the interactive widgets in each notebook
- Configure your specific requirements
- Get detailed cost breakdowns and recommendations

## 📁 **Project Structure**

```
pricing-notebook/
├── 00_setup_requirements.sql          # Initial database setup
├── 01_core_pricing_notebook.ipynb     # Core services pricing
├── 02_ai_services_pricing_notebook.ipynb  # AI/ML services pricing
├── 03_containers_pricing_notebook.ipynb   # Container services pricing
├── pdf_data_refresh.py                 # Automated pricing data refresh
├── requirements.txt                    # Python dependencies
└── README.md                          # This file
```

## 🔧 **Setup Requirements**

### **Snowflake Setup**
1. **Role**: `ACCOUNTADMIN` (for initial setup)
2. **Warehouse**: Any warehouse for running notebooks
3. **Network Access**: Internet access for PDF refresh (optional)

### **Python Dependencies**
```bash
pip install -r requirements.txt
```

## 📊 **Notebooks Overview**

### 🏢 **Core Pricing Notebook** (`01_core_pricing_notebook.ipynb`)

**Focus**: Virtual Warehouses and Storage
- ⚡ All warehouse sizes (X-Small to 6X-Large)
- 💾 Database, Time Travel, and Fail-safe storage
- 🌍 Regional pricing variations
- 📈 Usage pattern optimization
- 📤 Excel export for proposals

**Best For**: General Snowflake cost estimation, most common use case.

### 🤖 **AI Services Notebook** (`02_ai_services_pricing_notebook.ipynb`)

**Focus**: Cortex AI and ML Functions
- 🧠 Cortex AI Functions (Complete, Embed, Translate)
- 🔍 Cortex Search (Vector and hybrid search)
- 🎯 ML Functions (Anomaly Detection, Forecasting)
- 📊 Cortex Analyst (Natural language to SQL)
- 🔢 Token-based cost modeling

**Best For**: Organizations planning AI/ML workloads on Snowflake.

### 🐳 **Container Services Notebook** (`03_containers_pricing_notebook.ipynb`)

**Focus**: Snowpark Container Services
- 🖥️ Compute nodes (CPU, Memory, GPU)
- 💾 Container storage and volumes
- 🌐 Network and load balancing
- 📈 Auto-scaling cost modeling
- 🏗️ ROI vs. external platforms

**Best For**: Teams planning containerized applications and custom workloads.

## 💡 **Key Features**

### **Interactive Configuration**
- 🎛️ Streamlit widgets for easy input
- 💾 Session state management
- 🔄 Real-time cost calculations
- 📊 Interactive visualizations

### **Comprehensive Calculations**
- 💰 Monthly and annual cost estimates
- 📈 Growth scenario modeling
- 🌍 Multi-region cost variations
- 🎯 Edition-specific feature costs

### **Optimization Recommendations**
- 🔍 Cost reduction suggestions
- ⚡ Warehouse sizing guidance
- 💾 Storage optimization tips
- 🎯 Best practice recommendations

### **Professional Reporting**
- 📊 Excel export for proposals
- 📋 Copy-paste summaries
- 📈 Visual cost breakdowns
- 📄 Detailed documentation

## 🔄 **Data Refresh**

### **Automated PDF Refresh**
```python
python pdf_data_refresh.py
```

### **Manual Data Updates**
1. Download latest [Snowflake Credit Consumption Table](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
2. Review pricing changes
3. Update relevant tables in `PRICING_ESTIMATION.PRICING_DATA`
4. Validate calculations

### **Data Sources**
- ✅ Official Snowflake Credit Consumption Table
- ✅ Regional pricing documentation
- ✅ Storage cost tables by cloud provider
- ✅ Edition-specific feature matrices

## 🎯 **Usage Scenarios**

### **Sales Teams**
- 📋 **Prospect Evaluation**: Quickly estimate costs for potential customers
- 💼 **Proposal Generation**: Export professional cost breakdowns
- 🎯 **Competitive Analysis**: Compare costs across editions and regions
- 📈 **Growth Planning**: Model costs at different scales

### **Prospects & Customers**
- 💰 **Budget Planning**: Understand Snowflake investment requirements
- 🔍 **POC Sizing**: Right-size proof of concept environments
- 📊 **Migration Planning**: Estimate costs for data platform migrations
- 🎯 **Optimization**: Find cost-saving opportunities

### **Solution Architects**
- 🏗️ **Design Validation**: Ensure designs meet budget constraints
- ⚖️ **Trade-off Analysis**: Compare architectural alternatives
- 📈 **Capacity Planning**: Plan for growth and scaling
- 🎯 **Best Practices**: Apply optimization recommendations

## 🔧 **Customization**

### **Adding New Services**
1. Update `credit_consumption_rates` table with new service data
2. Add calculation logic to relevant notebook
3. Include in visualization and export functions

### **Regional Customization**
1. Update `regional_multipliers` table with your regions
2. Add region-specific pricing in `storage_pricing` table
3. Modify dropdown options in configuration sections

### **Company-Specific Modifications**
1. Add your logo and branding to notebook headers
2. Customize default values for your typical use cases
3. Add company-specific optimization recommendations

## 📚 **Methodology**

### **Cost Calculation Approach**
- **Compute**: Credits/hour × Usage hours × Regional multiplier × Credit cost
- **Storage**: TB/month × Storage rate × Regional factor
- **Features**: Service-specific consumption rates from official documentation

### **Data Accuracy**
- ✅ Based on official Snowflake pricing documentation
- ✅ Regular updates from Credit Consumption Table
- ✅ Validated against known pricing scenarios
- ✅ Accounts for regional variations and edition differences

### **Optimization Logic**
- 📊 Analyzes usage patterns for inefficiencies
- 🎯 Recommends right-sizing based on workload characteristics
- 💰 Identifies cost-saving features and configurations
- 📈 Suggests scaling strategies for growth

## 🆘 **Troubleshooting**

### **Common Issues**

**"Setup not found"**
- ✅ Run `00_setup_requirements.sql` first
- ✅ Verify `PRICING_ESTIMATION` database exists
- ✅ Check role permissions

**"No data in tables"**
- ✅ Ensure setup script completed successfully
- ✅ Check initial data insertion in setup
- ✅ Run data refresh if needed

**"Calculations seem incorrect"**
- ✅ Verify input parameters (hours, quantities)
- ✅ Check regional multipliers for your region
- ✅ Validate credit consumption rates

**"Performance issues"**
- ✅ Use appropriate warehouse size for notebooks
- ✅ Limit data refresh frequency
- ✅ Optimize query patterns in calculations

### **Getting Help**

**Technical Issues**
- 📋 Check `pdf_refresh_log` table for data issues
- 🔍 Review Snowflake query history for errors
- 📊 Validate input data ranges and formats

**Pricing Questions**
- 📖 Consult [Snowflake Pricing](https://www.snowflake.com/pricing/)
- 👥 Contact your Snowflake sales representative
- 📄 Review official [Credit Consumption Table](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)

## 🔄 **Version History**

### **v1.0** - Initial Release
- ✅ Core pricing notebook (Warehouses + Storage)
- ✅ Basic Streamlit integration
- ✅ Excel export functionality
- ✅ Setup and configuration framework

### **v1.1** - AI Services Integration
- ✅ AI services pricing notebook
- ✅ Cortex function cost modeling
- ✅ ML function pricing
- ✅ Enhanced optimization recommendations

### **v1.2** - Container Services
- ✅ Container services pricing notebook
- ✅ Compute node configurations
- ✅ Network and storage costs
- ✅ Scaling cost modeling

### **v1.3** - Automation & Refresh
- ✅ Automated PDF data refresh
- ✅ Data validation and integrity checks
- ✅ Enhanced error handling
- ✅ Comprehensive documentation

## 🤝 **Contributing**

### **Enhancement Ideas**
- 🔄 Additional service types (External Functions, Private Connectivity)
- 🌍 More granular regional pricing
- 📊 Advanced analytics and forecasting
- 🤖 ML-powered cost optimization

### **Development Guidelines**
- 📝 Document all methodologies clearly
- ✅ Test calculations against known scenarios
- 🎯 Focus on user experience and clarity
- 📊 Maintain data accuracy and freshness

## 📞 **Support**

For questions, suggestions, or issues:
1. 📋 Check the troubleshooting section
2. 📖 Review official Snowflake documentation
3. 👥 Contact your Snowflake representative
4. 🔧 Submit issues for framework improvements

---

**Built for Snowflake Users, by Snowflake Experts**

*This framework is designed to provide accurate, up-to-date cost estimation for all Snowflake services. Regular updates ensure alignment with the latest pricing and features.*

**Last Updated**: December 2024
**Framework Version**: 1.3
**Snowflake Compatibility**: All current editions and regions
