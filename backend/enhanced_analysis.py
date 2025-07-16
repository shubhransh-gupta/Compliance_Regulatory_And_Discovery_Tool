"""
Enhanced AI-powered analysis for regulatory circulars
Uses multiple approaches for better risk assessment and relevance scoring
"""

import re
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from .text_summarizer import TextSummarizer

class EnhancedCircularAnalyzer:
    def __init__(self):
        # Initialize text summarizer
        self.text_summarizer = TextSummarizer()
        # Risk keywords with weights
        self.risk_keywords = {
            'high_risk': {
                'penalty': 10, 'fine': 10, 'violation': 9, 'non-compliance': 9,
                'suspension': 10, 'revocation': 10, 'immediate': 8, 'urgent': 8,
                'mandatory': 7, 'compulsory': 7, 'cease': 9, 'stop': 8,
                'criminal': 10, 'prosecution': 9, 'legal action': 9,
                'regulatory action': 8, 'enforcement': 8
            },
            'medium_risk': {
                'compliance': 6, 'requirement': 5, 'guideline': 4, 'procedure': 4,
                'reporting': 5, 'disclosure': 5, 'audit': 6, 'review': 4,
                'implementation': 5, 'adherence': 6, 'monitoring': 5,
                'supervision': 5, 'oversight': 5
            },
            'low_risk': {
                'information': 2, 'clarification': 2, 'update': 3, 'notification': 2,
                'circular': 2, 'advisory': 3, 'guidance': 3, 'recommendation': 3,
                'suggestion': 2, 'best practice': 3
            }
        }
        
        # Time urgency indicators
        self.urgency_keywords = {
            'immediate': 10, 'urgent': 9, 'asap': 9, 'forthwith': 9,
            'within 7 days': 8, 'within 15 days': 7, 'within 30 days': 6,
            'within 60 days': 5, 'within 90 days': 4, 'quarterly': 3,
            'annually': 2, 'yearly': 2
        }
        
        # Financial impact indicators
        self.financial_keywords = {
            'crore': 8, 'lakh': 6, 'million': 7, 'billion': 9,
            'capital': 7, 'reserve': 6, 'provision': 6, 'loss': 7,
            'profit': 5, 'revenue': 5, 'cost': 5, 'expense': 5,
            'investment': 6, 'funding': 6, 'loan': 6, 'credit': 6
        }
    
    def analyze_circular(self, circular_data: Dict, company_data: Dict) -> Dict:
        """
        Comprehensive analysis of a circular against company parameters
        """
        title = circular_data.get('title', '').lower()
        content = circular_data.get('content', '').lower()
        summary = circular_data.get('summary', '').lower()
        
        # Combined text for analysis
        full_text = f"{title} {content} {summary}"
        
        # Perform various analyses
        risk_score = self._calculate_risk_score(full_text)
        urgency_score = self._calculate_urgency_score(full_text)
        financial_impact = self._calculate_financial_impact(full_text)
        relevance_score = self._calculate_relevance_score(full_text, company_data)
        
        # Determine overall severity
        severity = self._determine_severity(risk_score, urgency_score, financial_impact)
        
        # Generate action items
        action_items = self._generate_action_items(full_text, severity, company_data)
        
        # Calculate compliance timeline
        timeline = self._extract_timeline(full_text)
        
        # Generate clean summaries using text summarizer
        compliance_summary = self.text_summarizer.generate_compliance_summary(
            circular_data.get('title', ''), content
        )
        
        return {
            'risk_score': risk_score,
            'urgency_score': urgency_score,
            'financial_impact': financial_impact,
            'relevance_score': relevance_score,
            'severity': severity,
            'action_items': action_items,
            'timeline': timeline,
            'analysis_summary': compliance_summary['main_summary'],
            'clean_risk_factors': compliance_summary['risk_factors'],
            'key_requirements': compliance_summary['key_requirements'],
            'affected_areas': compliance_summary['affected_areas'],
            'urgency_level': compliance_summary['urgency_level']
        }
    
    def _calculate_risk_score(self, text: str) -> int:
        """Calculate risk score based on keyword analysis"""
        score = 0
        
        for risk_level, keywords in self.risk_keywords.items():
            for keyword, weight in keywords.items():
                count = len(re.findall(r'\b' + re.escape(keyword.lower()) + r'\b', text))
                if count > 0:
                    score += weight * count
        
        # Normalize to 0-100 scale
        return min(100, score)
    
    def _calculate_urgency_score(self, text: str) -> int:
        """Calculate urgency score based on time-related keywords"""
        score = 0
        
        for keyword, weight in self.urgency_keywords.items():
            if keyword.lower() in text:
                score += weight
        
        # Look for specific date patterns
        date_patterns = [
            r'within (\d+) days?',
            r'by (\d{1,2})[/-](\d{1,2})[/-](\d{4})',
            r'before (\d{1,2}) (\w+) (\d{4})'
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, text)
            if matches:
                score += 7  # Add urgency for specific dates
        
        return min(100, score)
    
    def _calculate_financial_impact(self, text: str) -> int:
        """Calculate potential financial impact"""
        score = 0
        
        # Look for monetary amounts
        money_patterns = [
            r'₹\s*(\d+(?:,\d+)*(?:\.\d+)?)\s*(crore|lakh|thousand)?',
            r'(\d+(?:,\d+)*(?:\.\d+)?)\s*(crore|lakh|thousand)',
            r'rs\.?\s*(\d+(?:,\d+)*(?:\.\d+)?)',
        ]
        
        for pattern in money_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    amount = match[0].replace(',', '')
                    unit = match[1].lower() if len(match) > 1 else ''
                    
                    try:
                        value = float(amount)
                        if 'crore' in unit:
                            score += min(20, value)  # Higher impact for crores
                        elif 'lakh' in unit:
                            score += min(15, value / 10)  # Medium impact for lakhs
                        else:
                            score += min(10, value / 100)  # Lower impact for thousands
                    except ValueError:
                        continue
        
        # Add score for financial keywords
        for keyword, weight in self.financial_keywords.items():
            if keyword in text:
                score += weight
        
        return min(100, score)
    
    def _calculate_relevance_score(self, text: str, company_data: Dict) -> int:
        """Calculate relevance score based on company parameters"""
        score = 0
        total_terms = 0
        
        # Check against company keywords
        if company_data.get('keywords'):
            for keyword in company_data['keywords']:
                total_terms += 1
                if keyword.lower() in text:
                    score += 20  # High weight for direct keyword match
        
        # Check against business lines
        if company_data.get('business_lines'):
            for business_line in company_data['business_lines']:
                total_terms += 1
                if business_line.lower() in text:
                    score += 15  # Medium-high weight for business line match
        
        # Check against products
        if company_data.get('products'):
            for product in company_data['products']:
                total_terms += 1
                if product.lower() in text:
                    score += 12  # Medium weight for product match
        
        # Check against applicable laws
        if company_data.get('laws'):
            for law in company_data['laws']:
                total_terms += 1
                if law.lower() in text:
                    score += 18  # High weight for law match
        
        # Check company type
        if company_data.get('company_type'):
            total_terms += 1
            if company_data['company_type'].lower() in text:
                score += 25  # Very high weight for company type match
        
        # Normalize score
        if total_terms > 0:
            return min(100, (score * 100) // (total_terms * 25))
        else:
            return 0
    
    def _determine_severity(self, risk_score: int, urgency_score: int, financial_impact: int) -> str:
        """Determine overall severity based on multiple factors"""
        combined_score = (risk_score * 0.4) + (urgency_score * 0.3) + (financial_impact * 0.3)
        
        if combined_score >= 70:
            return 'High'
        elif combined_score >= 40:
            return 'Medium'
        else:
            return 'Low'
    
    def _generate_action_items(self, text: str, severity: str, company_data: Dict) -> List[str]:
        """Generate specific and actionable items based on circular content"""
        actions = []
        
        # Extract key compliance requirements
        compliance_actions = self._extract_compliance_requirements(text)
        actions.extend(compliance_actions)
        
        # Add timeline-specific actions
        timeline = self._extract_timeline(text)
        if timeline:
            actions.append(f"Ensure compliance by {timeline} - set calendar reminders")
        
        # Specific content-based actions
        if 'reporting' in text:
            if 'monthly' in text:
                actions.append("Set up monthly reporting schedule and templates")
            elif 'quarterly' in text:
                actions.append("Establish quarterly reporting process and assign responsible team")
            else:
                actions.append("Review and update current reporting procedures to meet new requirements")
        
        if 'audit' in text:
            actions.append("Schedule internal audit review to assess compliance gaps")
            actions.append("Prepare audit documentation and evidence files")
        
        if 'disclosure' in text:
            actions.append("Update disclosure policies and review current disclosures for compliance")
            actions.append("Train relevant staff on new disclosure requirements")
        
        if 'training' in text or 'awareness' in text:
            actions.append("Develop training modules and schedule staff training sessions")
            actions.append("Create awareness materials and distribute to relevant departments")
        
        if 'system' in text or 'technology' in text or 'software' in text:
            actions.append("Assess current IT systems for compliance requirements")
            actions.append("Plan system upgrades or new implementations if needed")
        
        if 'penalty' in text or 'fine' in text:
            actions.append("Review current practices to avoid penalties - conduct risk assessment")
        
        if 'license' in text or 'registration' in text:
            actions.append("Verify license/registration status and renewal requirements")
        
        if 'capital' in text or 'reserve' in text:
            actions.append("Review capital adequacy and reserve requirements with finance team")
        
        if 'customer' in text or 'client' in text:
            actions.append("Update customer-facing processes and communication materials")
        
        # Add severity-based priority actions
        if severity == 'High':
            actions.insert(0, "🚨 URGENT: Immediate compliance team meeting required within 24 hours")
            actions.insert(1, "📋 Conduct detailed impact assessment on current business operations")
            actions.insert(2, "📅 Create detailed implementation timeline with milestones")
        elif severity == 'Medium':
            actions.insert(0, "⚠️ Schedule compliance review meeting within 7 days")
            actions.insert(1, "📊 Evaluate impact on business processes and identify changes needed")
        else:
            actions.insert(0, "📖 Review circular for informational awareness and future reference")
        
        # Remove duplicates and limit to top 8 actions
        unique_actions = list(dict.fromkeys(actions))  # Preserves order while removing duplicates
        return unique_actions[:8]
    
    def _extract_compliance_requirements(self, text: str) -> List[str]:
        """Extract specific compliance requirements from text"""
        requirements = []
        
        # Look for specific requirement patterns
        requirement_patterns = [
            r'shall (.*?)(?:\.|;|,)',
            r'must (.*?)(?:\.|;|,)',
            r'required to (.*?)(?:\.|;|,)',
            r'ensure that (.*?)(?:\.|;|,)',
            r'comply with (.*?)(?:\.|;|,)'
        ]
        
        for pattern in requirement_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches[:3]:  # Limit to top 3 matches per pattern
                if len(match.strip()) > 10 and len(match.strip()) < 100:  # Reasonable length
                    requirements.append(f"✅ Ensure compliance: {match.strip().capitalize()}")
        
        return requirements[:4]  # Limit to top 4 requirements
    
    def _extract_timeline(self, text: str) -> Optional[str]:
        """Extract compliance timeline from text"""
        timeline_patterns = [
            r'within (\d+) days?',
            r'by (\d{1,2})[/-](\d{1,2})[/-](\d{4})',
            r'before (\d{1,2}) (\w+) (\d{4})',
            r'effective from (\d{1,2})[/-](\d{1,2})[/-](\d{4})',
            r'with effect from (\d{1,2}) (\w+) (\d{4})'
        ]
        
        for pattern in timeline_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)
        
        return None
    
    def _generate_analysis_summary(self, risk_score: int, urgency_score: int, 
                                 financial_impact: int, relevance_score: int) -> str:
        """Generate a summary of the analysis"""
        summary_parts = []
        
        if risk_score >= 70:
            summary_parts.append("High compliance risk identified")
        elif risk_score >= 40:
            summary_parts.append("Moderate compliance risk")
        else:
            summary_parts.append("Low compliance risk")
        
        if urgency_score >= 70:
            summary_parts.append("immediate action required")
        elif urgency_score >= 40:
            summary_parts.append("timely response needed")
        
        if financial_impact >= 60:
            summary_parts.append("significant financial implications")
        elif financial_impact >= 30:
            summary_parts.append("moderate financial impact")
        
        if relevance_score >= 70:
            summary_parts.append("highly relevant to your business")
        elif relevance_score >= 40:
            summary_parts.append("moderately relevant")
        else:
            summary_parts.append("limited relevance")
        
        return "; ".join(summary_parts).capitalize() + "."
