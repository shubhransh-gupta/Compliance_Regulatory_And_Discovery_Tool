"""
Company Configuration Module for Navi Regulatory Compliance Tool
Based on PRD Section 6.1 - Data Ingestion (Fixed Data)
"""
import json
import sqlite3
from datetime import datetime

class NaviCompanyConfig:
    """Configuration class containing Navi's company parameters and business context"""
    
    # Default Company Parameters
    COMPANY_NAME = "Navi Technologies Limited"
    
    LICENSING_DETAILS = {
        "NBFC": {
            "license_number": "N-14.03268",
            "issued_by": "RBI",
            "category": "NBFC-Investment and Credit Company",
            "date_of_registration": "2020-12-15"
        },
        "PAYMENT_AGGREGATOR": {
            "license_number": "PA_LICENSE_001",
            "issued_by": "RBI", 
            "category": "Payment Aggregator",
            "status": "Applied/Under Process"
        }
    }
    
    NATURE_OF_COMPANY = [
        "Digital Lending",
        "Personal Loans", 
        "Digital Payments",
        "Financial Technology",
        "NBFC Operations"
    ]
    
    PRODUCTS_SERVICES = {
        "lending": [
            "Personal Loans",
            "Instant Personal Loans",
            "Digital Lending Platform",
            "Credit Assessment",
            "Loan Management System"
        ],
        "payments": [
            "Digital Payment Solutions",
            "Payment Gateway Services", 
            "UPI Integration",
            "Payment Processing"
        ],
        "technology": [
            "Mobile Application",
            "Web Platform",
            "API Services",
            "Data Analytics"
        ]
    }
    
    # Underlying Laws & Regulations
    BASE_LAWS = {
        "RBI": [
            "Reserve Bank of India Act, 1934",
            "Banking Regulation Act, 1949", 
            "NBFC Directions",
            "Master Direction on NBFC",
            "Payment and Settlement Systems Act, 2007",
            "Digital Lending Guidelines"
        ],
        "SEBI": [
            "Securities and Exchange Board of India Act, 1992",
            "SEBI (Investment Advisers) Regulations, 2013"
        ],
        "IRDAI": [
            "Insurance Regulatory and Development Authority Act, 1999",
            "Insurance Distribution Regulations"
        ],
        "NPCI": [
            "UPI Operating Guidelines",
            "IMPS Guidelines",
            "Digital Payment Security Standards"
        ]
    }
    
    # Regulator Website Links
    REGULATOR_URLS = {
        "RBI": {
            "main": "https://www.rbi.org.in/",
            "notifications": "https://www.rbi.org.in/Scripts/NotificationUser.aspx",
            "press_releases": "https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx",
            "master_directions": "https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx"
        },
        "SEBI": {
            "main": "https://www.sebi.gov.in/",
            "circulars": "https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListingAll=yes"
        },
        "IRDAI": {
            "main": "https://www.irdai.gov.in/",
            "circulars": "https://www.irdai.gov.in/admincms/cms/Circulars.aspx"
        },
        "NPCI": {
            "main": "https://www.npci.org.in/",
            "circulars": "https://www.npci.org.in/what-we-do/upi/upi-circulars"
        }
    }
    
    # Relevant Keywords for Navi's Business
    RELEVANT_KEYWORDS = {
        "high_priority": [
            "NBFC", "Non-Banking Financial Company", "digital lending", 
            "personal loan", "payment aggregator", "fintech", "lending platform"
        ],
        "medium_priority": [
            "digital payment", "UPI", "mobile banking", "credit assessment",
            "loan management", "financial technology", "API", "data protection"
        ],
        "compliance_terms": [
            "compliance", "penalty", "fine", "violation", "mandatory", 
            "required", "deadline", "timeline", "reporting", "audit"
        ],
        "risk_terms": [
            "risk management", "capital adequacy", "provisioning", 
            "credit risk", "operational risk", "cyber security"
        ]
    }
    
    # Internal Teams & Functions
    INTERNAL_TEAMS = {
        "Legal": {
            "functions": [
                "Regulatory compliance", "Legal documentation", "Contract review",
                "Regulatory filing", "Legal risk assessment", "Policy drafting"
            ],
            "head": "Chief Legal Officer",
            "contact": "legal@navi.com"
        },
        "Product": {
            "functions": [
                "Product development", "Feature design", "User experience",
                "Product roadmap", "Market research", "Product compliance"
            ],
            "head": "Chief Product Officer", 
            "contact": "product@navi.com"
        },
        "Technology": {
            "functions": [
                "System development", "API integration", "Security implementation",
                "Infrastructure management", "Data management", "Technical compliance"
            ],
            "head": "Chief Technology Officer",
            "contact": "tech@navi.com"
        },
        "Operations": {
            "functions": [
                "Process management", "Operational compliance", "Vendor management",
                "Service delivery", "Quality assurance", "Process optimization"
            ],
            "head": "Chief Operating Officer",
            "contact": "operations@navi.com"
        },
        "Risk": {
            "functions": [
                "Risk assessment", "Risk monitoring", "Compliance monitoring",
                "Risk reporting", "Risk mitigation", "Regulatory risk management"
            ],
            "head": "Chief Risk Officer",
            "contact": "risk@navi.com"
        },
        "Finance": {
            "functions": [
                "Financial reporting", "Capital management", "Financial compliance",
                "Budgeting", "Financial risk", "Regulatory reporting"
            ],
            "head": "Chief Financial Officer",
            "contact": "finance@navi.com"
        }
    }
    
    # Risk Thresholds (As per PRD Section 6.1)
    RISK_THRESHOLDS = {
        "monetary": {
            "high": 1000000,  # ₹10 lakhs and above
            "medium": 100000,  # ₹1 lakh to ₹10 lakhs
            "low": 0  # Below ₹1 lakh
        },
        "time_urgency": {
            "high": 7,  # 7 days or less
            "medium": 30,  # 8-30 days
            "low": 90  # More than 30 days
        },
        "complexity": {
            "high": [
                "core system architecture changes", "cross-departmental integration",
                "regulatory filing", "license modification", "policy overhaul"
            ],
            "medium": [
                "process modification", "system configuration", "team training",
                "documentation update", "vendor coordination"
            ],
            "low": [
                "minor configuration", "single team effort", "documentation only",
                "notification only", "awareness communication"
            ]
        }
    }
    
    @classmethod
    def get_relevant_keywords_for_content(cls, content_lower):
        """Get relevance score for content based on Navi's business keywords"""
        score = 0
        
        # High priority keywords
        for keyword in cls.RELEVANT_KEYWORDS["high_priority"]:
            if keyword.lower() in content_lower:
                score += 5
        
        # Medium priority keywords  
        for keyword in cls.RELEVANT_KEYWORDS["medium_priority"]:
            if keyword.lower() in content_lower:
                score += 3
                
        # Compliance terms
        for keyword in cls.RELEVANT_KEYWORDS["compliance_terms"]:
            if keyword.lower() in content_lower:
                score += 2
                
        # Risk terms
        for keyword in cls.RELEVANT_KEYWORDS["risk_terms"]:
            if keyword.lower() in content_lower:
                score += 2
                
        return score
    
    @classmethod
    def is_relevant_to_navi(cls, title, content):
        """Determine if a circular is relevant to Navi's business"""
        combined_text = f"{title} {content}".lower()
        relevance_score = cls.get_relevant_keywords_for_content(combined_text)
        
        # Threshold for relevance (configurable)
        return relevance_score >= 3
    
    @classmethod
    def suggest_owner_team(cls, action_description):
        """Suggest the most appropriate team for an action item"""
        action_lower = action_description.lower()
        
        # Define action patterns and corresponding teams
        team_patterns = {
            "Legal": [
                "legal", "compliance", "regulatory", "policy", "documentation",
                "filing", "license", "agreement", "contract", "audit"
            ],
            "Technology": [
                "system", "technical", "API", "integration", "security", 
                "infrastructure", "database", "software", "development"
            ],
            "Product": [
                "product", "feature", "user", "design", "interface",
                "customer", "experience", "functionality"
            ],
            "Operations": [
                "process", "operational", "vendor", "service", "delivery",
                "quality", "workflow", "procedure"
            ],
            "Risk": [
                "risk", "assessment", "monitoring", "mitigation", "control",
                "evaluation", "analysis"
            ],
            "Finance": [
                "financial", "capital", "budget", "cost", "revenue",
                "accounting", "reporting", "provision"
            ]
        }
        
        # Score each team based on keyword matches
        team_scores = {}
        for team, keywords in team_patterns.items():
            score = sum(1 for keyword in keywords if keyword in action_lower)
            if score > 0:
                team_scores[team] = score
        
        # Return team with highest score, default to Legal for regulatory matters
        if team_scores:
            return max(team_scores.items(), key=lambda x: x[1])[0]
        else:
            return "Legal"  # Default for regulatory compliance
            
    @classmethod
    def get_config_from_db(cls, db_manager):
        """
        Get configuration from database if available,
        otherwise return the default config
        """
        try:
            # Try to get from database
            conn = db_manager.get_connection()
            cursor = conn.cursor()
            
            # Get company name
            cursor.execute("SELECT config_value FROM company_config WHERE config_key = 'company_name'")
            result = cursor.fetchone()
            if result:
                cls.COMPANY_NAME = result[0]
            
            # Get licensing details
            cursor.execute("SELECT config_value FROM company_config WHERE config_key = 'licensing_details'")
            result = cursor.fetchone()
            if result:
                cls.LICENSING_DETAILS = json.loads(result[0])
            
            # Get nature of company
            cursor.execute("SELECT config_value FROM company_config WHERE config_key = 'nature_of_company'")
            result = cursor.fetchone()
            if result:
                cls.NATURE_OF_COMPANY = json.loads(result[0])
            
            # Get products and services
            cursor.execute("SELECT config_value FROM company_config WHERE config_key = 'products_services'")
            result = cursor.fetchone()
            if result:
                cls.PRODUCTS_SERVICES = json.loads(result[0])
            
            # Get relevant keywords
            cursor.execute("SELECT config_value FROM company_config WHERE config_key = 'relevant_keywords'")
            result = cursor.fetchone()
            if result:
                cls.RELEVANT_KEYWORDS = json.loads(result[0])
            
            # Get internal teams
            cursor.execute("SELECT config_value FROM company_config WHERE config_key = 'internal_teams'")
            result = cursor.fetchone()
            if result:
                cls.INTERNAL_TEAMS = json.loads(result[0])
            
            conn.close()
            return True
        except Exception as e:
            print(f"Error loading config from DB: {e}")
            return False
    
    @classmethod
    def save_config_to_db(cls, db_manager, config_data):
        """
        Save configuration to database
        """
        try:
            conn = db_manager.get_connection()
            cursor = conn.cursor()
            
            # Update company name
            if 'company_name' in config_data:
                cursor.execute(
                    "INSERT OR REPLACE INTO company_config (config_key, config_value, updated_at) VALUES (?, ?, ?)",
                    ('company_name', config_data['company_name'], datetime.now().isoformat())
                )
            
            # Update licensing details
            if 'licensing_details' in config_data:
                cursor.execute(
                    "INSERT OR REPLACE INTO company_config (config_key, config_value, updated_at) VALUES (?, ?, ?)",
                    ('licensing_details', json.dumps(config_data['licensing_details']), datetime.now().isoformat())
                )
            
            # Update nature of company
            if 'nature_of_company' in config_data:
                cursor.execute(
                    "INSERT OR REPLACE INTO company_config (config_key, config_value, updated_at) VALUES (?, ?, ?)",
                    ('nature_of_company', json.dumps(config_data['nature_of_company']), datetime.now().isoformat())
                )
            
            # Update products and services
            if 'products_services' in config_data:
                cursor.execute(
                    "INSERT OR REPLACE INTO company_config (config_key, config_value, updated_at) VALUES (?, ?, ?)",
                    ('products_services', json.dumps(config_data['products_services']), datetime.now().isoformat())
                )
            
            # Update relevant keywords
            if 'relevant_keywords' in config_data:
                cursor.execute(
                    "INSERT OR REPLACE INTO company_config (config_key, config_value, updated_at) VALUES (?, ?, ?)",
                    ('relevant_keywords', json.dumps(config_data['relevant_keywords']), datetime.now().isoformat())
                )
            
            # Update internal teams
            if 'internal_teams' in config_data:
                cursor.execute(
                    "INSERT OR REPLACE INTO company_config (config_key, config_value, updated_at) VALUES (?, ?, ?)",
                    ('internal_teams', json.dumps(config_data['internal_teams']), datetime.now().isoformat())
                )
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error saving config to DB: {e}")
            return False
