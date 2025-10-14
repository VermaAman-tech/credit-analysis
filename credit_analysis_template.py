"""
Credit Analysis System - Starter Template
==========================================
A multi-page credit analysis tool with Gradio UI that processes different types of
financial data and generates comprehensive analysis reports.

WORKFLOW:
1. User navigates through 8 pages, filling forms and uploading PDFs
2. Data is collected and stored as JSON for each page
3. Individual LLM calls process each data type with specific prompts
4. Final LLM call finds cross-relations between all analyses
5. Results displayed in comprehensive dashboard

ARCHITECTURE:
- DataCollector: Manages data from all pages
- PromptManager: Handles different system prompts
- AnalysisEngine: Processes data with LLM
- ResultsDisplay: Formats and shows results
"""

import gradio as gr
import json
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import PyPDF2

# ============================================================================
# DATA MODELS - Define your data structures here
# ============================================================================

@dataclass
class PageData:
    """Base class for page data"""
    page_name: str
    timestamp: str
    data: Dict[str, Any]

class DataCollector:
    """Manages all collected data across pages"""
    
    def __init__(self):
        self.data = {
            'page1_company_info': {},
            'page2_financial_statements': {},
            'page3_cash_flow': {},
            'page4_debt_structure': {},
            'page5_market_analysis': {},
            'page6_management': {},
            'page7_collateral': {},
            'page8_additional_docs': {}
        }
        self.pdf_contents = {}
    
    def update_page_data(self, page_name: str, data: Dict[str, Any]):
        """Update data for a specific page"""
        self.data[page_name] = {
            'timestamp': datetime.now().isoformat(),
            'data': data
        }
    
    def add_pdf_content(self, page_name: str, filename: str, content: str):
        """Store extracted PDF content"""
        if page_name not in self.pdf_contents:
            self.pdf_contents[page_name] = {}
        self.pdf_contents[page_name][filename] = content
    
    def get_all_data(self) -> Dict[str, Any]:
        """Get all collected data"""
        return {
            'form_data': self.data,
            'pdf_contents': self.pdf_contents,
            'collection_complete': datetime.now().isoformat()
        }
    
    def export_json(self, filepath: str = 'credit_analysis_data.json'):
        """Export all data to JSON file"""
        with open(filepath, 'w') as f:
            json.dump(self.get_all_data(), f, indent=2)
        return filepath

# ============================================================================
# PDF PROCESSING
# ============================================================================

def extract_pdf_text(pdf_file) -> str:
    """Extract text from uploaded PDF"""
    if pdf_file is None:
        return ""
    
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file.name)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        return f"Error extracting PDF: {str(e)}"

# ============================================================================
# PROMPT MANAGEMENT
# ============================================================================

class PromptManager:
    """Manages system prompts for different analysis types"""
    
    # Define your system prompts here
    PROMPTS = {
        'page1_company_info': """
        You are a credit analyst specializing in company evaluation.
        Analyze the company information provided and assess:
        - Business model viability
        - Industry position
        - Company history and reputation
        Provide structured analysis with risk ratings.
        """,
        
        'page2_financial_statements': """
        You are a financial statement analyst.
        Analyze the financial data and calculate:
        - Liquidity ratios (Current ratio, Quick ratio)
        - Profitability ratios (ROE, ROA, Profit margins)
        - Leverage ratios (Debt-to-Equity, Interest Coverage)
        Provide insights on financial health.
        """,
        
        'page3_cash_flow': """
        You are a cash flow analyst.
        Evaluate cash flow patterns and assess:
        - Operating cash flow strength
        - Free cash flow generation
        - Cash conversion cycle
        Flag any red flags in cash management.
        """,
        
        'page4_debt_structure': """
        You are a debt structure analyst.
        Analyze existing debt obligations:
        - Debt maturity profile
        - Interest rate exposure
        - Covenant compliance
        Assess refinancing risks.
        """,
        
        'page5_market_analysis': """
        You are a market and industry analyst.
        Evaluate market position:
        - Market share and trends
        - Competitive advantages
        - Industry outlook
        """,
        
        'page6_management': """
        You are a management quality analyst.
        Assess management team:
        - Experience and track record
        - Corporate governance
        - Strategic vision
        """,
        
        'page7_collateral': """
        You are a collateral valuation expert.
        Evaluate collateral quality:
        - Asset valuation
        - Liquidation value
        - Security position
        """,
        
        'page8_additional_docs': """
        You are a comprehensive document analyst.
        Review additional documentation for:
        - Legal considerations
        - Regulatory compliance
        - Additional risk factors
        """,
        
        'cross_analysis': """
        You are a senior credit analyst providing final credit decision.
        Synthesize all individual analyses to:
        1. Identify correlations and contradictions
        2. Calculate overall credit score
        3. Provide credit recommendation (Approve/Reject/Further Review)
        4. Suggest credit terms if applicable
        5. Highlight key risk factors and mitigants
        
        Provide a comprehensive executive summary with actionable insights.
        """
    }
    
    @classmethod
    def get_prompt(cls, page_name: str) -> str:
        """Get system prompt for specific page"""
        return cls.PROMPTS.get(page_name, "Analyze the provided data.")
    
    @classmethod
    def get_cross_analysis_prompt(cls) -> str:
        """Get prompt for final cross-analysis"""
        return cls.PROMPTS['cross_analysis']

# ============================================================================
# ANALYSIS ENGINE - Replace with your LLM API calls
# ============================================================================

class AnalysisEngine:
    """Processes data and generates analysis using LLM"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        # Initialize your LLM client here (OpenAI, Anthropic, etc.)
        # self.client = YourLLMClient(api_key=api_key)
    
    def analyze_page_data(self, page_name: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze data from a specific page
        
        TO IMPLEMENT: Replace this with actual LLM API call
        """
        system_prompt = PromptManager.get_prompt(page_name)
        user_content = json.dumps(data, indent=2)
        
        # PLACEHOLDER - Replace with actual LLM call
        # response = self.client.chat.completions.create(
        #     model="gpt-4",
        #     messages=[
        #         {"role": "system", "content": system_prompt},
        #         {"role": "user", "content": user_content}
        #     ]
        # )
        # analysis = response.choices[0].message.content
        
        # Simulated response for template
        analysis = f"""
        ANALYSIS FOR {page_name.upper()}:
        ========================
        [This is a placeholder. Replace with actual LLM analysis]
        
        Data received: {len(str(data))} characters
        System Prompt Used: {system_prompt[:100]}...
        
        Key Findings:
        - Finding 1 based on data
        - Finding 2 based on data
        - Risk assessment
        
        Metrics Calculated:
        - Metric 1: [value]
        - Metric 2: [value]
        
        Recommendation: [To be generated by LLM]
        """
        
        return {
            'page': page_name,
            'analysis': analysis,
            'timestamp': datetime.now().isoformat(),
            'status': 'completed'
        }
    
    def cross_analyze(self, all_analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Perform cross-analysis of all page analyses
        
        TO IMPLEMENT: Replace with actual LLM API call
        """
        system_prompt = PromptManager.get_cross_analysis_prompt()
        user_content = json.dumps(all_analyses, indent=2)
        
        # PLACEHOLDER - Replace with actual LLM call
        cross_analysis = f"""
        COMPREHENSIVE CREDIT ANALYSIS REPORT
        ====================================
        
        EXECUTIVE SUMMARY:
        [Cross-analysis of all data points]
        
        CREDIT SCORE: 72/100 (Placeholder)
        
        RECOMMENDATION: Further Review Required
        
        KEY STRENGTHS:
        - Strong cash flow generation
        - Solid management team
        - Adequate collateral
        
        KEY CONCERNS:
        - High leverage ratio
        - Industry headwinds
        - Covenant compliance risks
        
        CROSS-CORRELATIONS:
        1. Financial strength vs Market position
        2. Debt structure vs Cash flow adequacy
        3. Management quality vs Historical performance
        
        SUGGESTED TERMS:
        - Credit Amount: [Based on analysis]
        - Interest Rate: [Risk-adjusted]
        - Tenor: [Based on cash flow projections]
        - Covenants: [Specific recommendations]
        
        NEXT STEPS:
        1. Verify specific data points
        2. Request additional documentation
        3. Final credit committee review
        """
        
        return {
            'cross_analysis': cross_analysis,
            'credit_score': 72,  # Placeholder
            'recommendation': 'FURTHER_REVIEW',
            'timestamp': datetime.now().isoformat()
        }

# ============================================================================
# GRADIO UI COMPONENTS
# ============================================================================

# Global data collector
data_collector = DataCollector()
analysis_engine = AnalysisEngine()

# Store individual analyses
individual_analyses = []
final_analysis = None

def save_page1_data(company_name, industry, years_in_business, revenue, pdf_file):
    """Save Page 1: Company Information"""
    data = {
        'company_name': company_name,
        'industry': industry,
        'years_in_business': years_in_business,
        'annual_revenue': revenue,
    }
    
    if pdf_file is not None:
        pdf_text = extract_pdf_text(pdf_file)
        data_collector.add_pdf_content('page1_company_info', pdf_file.name, pdf_text)
        data['pdf_uploaded'] = pdf_file.name
    
    data_collector.update_page_data('page1_company_info', data)
    return "✅ Page 1 data saved successfully!"

def save_page2_data(total_assets, total_liabilities, revenue, net_income, pdf_file):
    """Save Page 2: Financial Statements"""
    data = {
        'total_assets': total_assets,
        'total_liabilities': total_liabilities,
        'revenue': revenue,
        'net_income': net_income,
    }
    
    if pdf_file is not None:
        pdf_text = extract_pdf_text(pdf_file)
        data_collector.add_pdf_content('page2_financial_statements', pdf_file.name, pdf_text)
        data['pdf_uploaded'] = pdf_file.name
    
    data_collector.update_page_data('page2_financial_statements', data)
    return "✅ Page 2 data saved successfully!"

# Add similar functions for pages 3-8...
def save_page3_data(operating_cf, investing_cf, financing_cf):
    """Save Page 3: Cash Flow"""
    data = {
        'operating_cash_flow': operating_cf,
        'investing_cash_flow': investing_cf,
        'financing_cash_flow': financing_cf,
    }
    data_collector.update_page_data('page3_cash_flow', data)
    return "✅ Page 3 data saved successfully!"

def save_page4_data(total_debt, short_term_debt, long_term_debt, interest_rate):
    """Save Page 4: Debt Structure"""
    data = {
        'total_debt': total_debt,
        'short_term_debt': short_term_debt,
        'long_term_debt': long_term_debt,
        'weighted_avg_interest_rate': interest_rate,
    }
    data_collector.update_page_data('page4_debt_structure', data)
    return "✅ Page 4 data saved successfully!"

def run_complete_analysis():
    """Run analysis on all collected data"""
    global individual_analyses, final_analysis
    
    individual_analyses = []
    all_data = data_collector.get_all_data()
    
    # Analyze each page's data
    for page_name, page_data in all_data['form_data'].items():
        if page_data:  # Only analyze if data exists
            analysis = analysis_engine.analyze_page_data(page_name, page_data)
            individual_analyses.append(analysis)
    
    # Perform cross-analysis
    if individual_analyses:
        final_analysis = analysis_engine.cross_analyze(individual_analyses)
    
    # Export all data
    data_collector.export_json()
    
    return format_results_display()

def format_results_display():
    """Format analysis results for display"""
    if not individual_analyses:
        return "No analysis performed yet. Please fill in the forms first."
    
    output = "# CREDIT ANALYSIS RESULTS\n\n"
    
    # Individual analyses
    output += "## Individual Page Analyses\n\n"
    for analysis in individual_analyses:
        output += f"### {analysis['page']}\n"
        output += f"{analysis['analysis']}\n\n"
        output += "---\n\n"
    
    # Cross analysis
    if final_analysis:
        output += "## Comprehensive Cross-Analysis\n\n"
        output += final_analysis['cross_analysis']
        output += f"\n\n**Credit Score:** {final_analysis['credit_score']}/100\n"
        output += f"**Recommendation:** {final_analysis['recommendation']}\n"
    
    return output

# ============================================================================
# GRADIO INTERFACE
# ============================================================================

def create_ui():
    """Create the multi-page Gradio interface"""
    
    with gr.Blocks(title="Credit Analysis System", theme=gr.themes.Soft()) as app:
        gr.Markdown("# 🏦 Credit Analysis System")
        gr.Markdown("Navigate through each page to input data, then run comprehensive analysis.")
        
        with gr.Tabs():
            # PAGE 1: Company Information
            with gr.Tab("1️⃣ Company Info"):
                gr.Markdown("### Company Information")
                with gr.Row():
                    company_name = gr.Textbox(label="Company Name", placeholder="ABC Corp")
                    industry = gr.Textbox(label="Industry", placeholder="Manufacturing")
                with gr.Row():
                    years_in_business = gr.Number(label="Years in Business", value=0)
                    revenue = gr.Number(label="Annual Revenue ($)", value=0)
                pdf1 = gr.File(label="Upload Company Documents (PDF)", file_types=[".pdf"])
                save_btn1 = gr.Button("Save Page 1", variant="primary")
                status1 = gr.Textbox(label="Status", interactive=False)
                
                save_btn1.click(
                    save_page1_data,
                    inputs=[company_name, industry, years_in_business, revenue, pdf1],
                    outputs=status1
                )
            
            # PAGE 2: Financial Statements
            with gr.Tab("2️⃣ Financial Statements"):
                gr.Markdown("### Financial Statement Data")
                with gr.Row():
                    total_assets = gr.Number(label="Total Assets ($)", value=0)
                    total_liabilities = gr.Number(label="Total Liabilities ($)", value=0)
                with gr.Row():
                    revenue2 = gr.Number(label="Total Revenue ($)", value=0)
                    net_income = gr.Number(label="Net Income ($)", value=0)
                pdf2 = gr.File(label="Upload Financial Statements (PDF)", file_types=[".pdf"])
                save_btn2 = gr.Button("Save Page 2", variant="primary")
                status2 = gr.Textbox(label="Status", interactive=False)
                
                save_btn2.click(
                    save_page2_data,
                    inputs=[total_assets, total_liabilities, revenue2, net_income, pdf2],
                    outputs=status2
                )
            
            # PAGE 3: Cash Flow
            with gr.Tab("3️⃣ Cash Flow"):
                gr.Markdown("### Cash Flow Analysis")
                operating_cf = gr.Number(label="Operating Cash Flow ($)", value=0)
                investing_cf = gr.Number(label="Investing Cash Flow ($)", value=0)
                financing_cf = gr.Number(label="Financing Cash Flow ($)", value=0)
                save_btn3 = gr.Button("Save Page 3", variant="primary")
                status3 = gr.Textbox(label="Status", interactive=False)
                
                save_btn3.click(
                    save_page3_data,
                    inputs=[operating_cf, investing_cf, financing_cf],
                    outputs=status3
                )
            
            # PAGE 4: Debt Structure
            with gr.Tab("4️⃣ Debt Structure"):
                gr.Markdown("### Debt Obligations")
                total_debt = gr.Number(label="Total Debt ($)", value=0)
                short_term_debt = gr.Number(label="Short-term Debt ($)", value=0)
                long_term_debt = gr.Number(label="Long-term Debt ($)", value=0)
                interest_rate = gr.Number(label="Weighted Avg Interest Rate (%)", value=0)
                save_btn4 = gr.Button("Save Page 4", variant="primary")
                status4 = gr.Textbox(label="Status", interactive=False)
                
                save_btn4.click(
                    save_page4_data,
                    inputs=[total_debt, short_term_debt, long_term_debt, interest_rate],
                    outputs=status4
                )
            
            # PAGES 5-8: Add your custom fields here
            with gr.Tab("5️⃣ Market Analysis"):
                gr.Markdown("### Market & Industry Analysis")
                gr.Markdown("*Add your fields here following the same pattern*")
                # Add your fields...
            
            with gr.Tab("6️⃣ Management"):
                gr.Markdown("### Management Quality Assessment")
                gr.Markdown("*Add your fields here following the same pattern*")
                # Add your fields...
            
            with gr.Tab("7️⃣ Collateral"):
                gr.Markdown("### Collateral Evaluation")
                gr.Markdown("*Add your fields here following the same pattern*")
                # Add your fields...
            
            with gr.Tab("8️⃣ Additional Docs"):
                gr.Markdown("### Additional Documentation")
                gr.Markdown("*Add your fields here following the same pattern*")
                # Add your fields...
            
            # ANALYSIS TAB
            with gr.Tab("📊 Analysis Results"):
                gr.Markdown("### Comprehensive Credit Analysis")
                gr.Markdown("Click below to analyze all collected data")
                
                analyze_btn = gr.Button("🔍 Run Complete Analysis", variant="primary", size="lg")
                results_display = gr.Markdown()
                
                analyze_btn.click(
                    run_complete_analysis,
                    outputs=results_display
                )
                
                gr.Markdown("---")
                gr.Markdown("*Analysis results will include individual page insights and cross-correlation analysis*")
    
    return app

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    app = create_ui()
    app.launch(share=False)