"""
Action Item Management System for Navi Regulatory Compliance Tool
Based on PRD Section 6.4 - Analysis & Action Item Management
"""

import re
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from .company_config import NaviCompanyConfig

class ActionItemManager:
    """Manages action item extraction, assignment, and tracking"""
    
    def __init__(self):
        self.config = NaviCompanyConfig()
    
    def extract_action_items(self, content: str, title: str) -> List[Dict]:
        """
        Extract both direct and implication-based action items from regulatory content
        Returns list of action items with details
        """
        action_items = []
        content_lower = content.lower()
        
        # 1. Extract Direct Action Items (explicitly stated)
        direct_actions = self._extract_direct_actions(content, title)
        action_items.extend(direct_actions)
        
        # 2. Extract Implication-Based Action Items (inferred)
        implied_actions = self._extract_implied_actions(content, title)
        action_items.extend(implied_actions)
        
        # 3. Process each action item with additional details
        processed_actions = []
        for action in action_items:
            processed_action = self._process_action_item(action, content, title)
            processed_actions.append(processed_action)
        
        return processed_actions
    
    def _extract_direct_actions(self, content: str, title: str) -> List[Dict]:
        """Extract explicitly stated action items from content"""
        direct_actions = []
        
        # Patterns for direct actions
        action_patterns = [
            r'(must|shall|required to|need to|should)\s+([^.]{20,200})',
            r'(companies|banks|NBFCs|entities)\s+(must|shall|are required to)\s+([^.]{20,200})',
            r'(submit|file|report|implement|establish|ensure|maintain|comply)\s+([^.]{20,200})',
            r'(within|by|before)\s+([^.]{10,100})',
            r'(penalty|fine|action)\s+([^.]{20,150})'
        ]
        
        for pattern in action_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                action_text = match.group(0).strip()
                if len(action_text) > 20:  # Filter out very short matches
                    direct_actions.append({
                        "type": "direct",
                        "description": action_text,
                        "source_text": action_text,
                        "confidence": "high"
                    })
        
        return direct_actions[:10]  # Limit to top 10 direct actions
    
    def _extract_implied_actions(self, content: str, title: str) -> List[Dict]:
        """Extract implication-based action items"""
        implied_actions = []
        content_lower = content.lower()
        
        # Implication patterns based on common regulatory requirements
        implications = {
            # Product/System Changes
            "product_changes": {
                "triggers": ["new requirement", "change in", "modification", "update", "revision"],
                "action": "Review and update product features/parameters to ensure compliance",
                "team": "Product"
            },
            
            # Policy Updates
            "policy_updates": {
                "triggers": ["policy", "procedure", "guideline", "framework", "process"],
                "action": "Update internal policies and procedures to align with new requirements",
                "team": "Legal"
            },
            
            # System Changes
            "system_changes": {
                "triggers": ["system", "technical", "infrastructure", "integration", "API"],
                "action": "Assess and implement necessary system/technical changes",
                "team": "Technology"
            },
            
            # Training Requirements
            "training": {
                "triggers": ["awareness", "training", "education", "knowledge"],
                "action": "Conduct staff training on new regulatory requirements",
                "team": "Operations"
            },
            
            # Risk Assessment
            "risk_assessment": {
                "triggers": ["risk", "assessment", "evaluation", "monitoring"],
                "action": "Conduct risk assessment for new regulatory requirements",
                "team": "Risk"
            },
            
            # Regulatory Clarification
            "clarification": {
                "triggers": ["unclear", "ambiguous", "interpretation", "guidance"],
                "action": "Engage with regulator for clarification on requirements",
                "team": "Legal"
            }
        }
        
        for implication_type, details in implications.items():
            if any(trigger in content_lower for trigger in details["triggers"]):
                implied_actions.append({
                    "type": "implied",
                    "description": details["action"],
                    "source_text": f"Inferred from: {title}",
                    "confidence": "medium",
                    "suggested_team": details["team"],
                    "implication_type": implication_type
                })
        
        return implied_actions
    
    def _process_action_item(self, action: Dict, content: str, title: str) -> Dict:
        """Process action item with owner, timeline, risk, and other details"""
        
        # 1. Determine Owner
        suggested_owner = self._determine_owner(action, content)
        
        # 2. Extract Timeline
        timeline = self._extract_timeline(action, content)
        
        # 3. Assess Risk
        risk_assessment = self._assess_action_risk(action, content, timeline)
        
        # 4. Generate unique ID
        action_id = self._generate_action_id(action, title)
        
        processed_action = {
            "id": action_id,
            "description": action["description"],
            "type": action["type"],
            "source_text": action["source_text"],
            "confidence": action["confidence"],
            "owner": {
                "suggested_team": suggested_owner,
                "assigned_team": None,  # To be assigned by user
                "assigned_person": None
            },
            "timeline": timeline,
            "risk": risk_assessment,
            "status": "Pending",
            "created_date": datetime.now().isoformat(),
            "updated_date": datetime.now().isoformat(),
            "completion_date": None,
            "notes": "",
            "circular_title": title
        }
        
        return processed_action
    
    def _determine_owner(self, action: Dict, content: str) -> str:
        """Determine the most appropriate team owner for the action"""
        
        # Use suggested team if available (from implied actions)
        if "suggested_team" in action:
            return action["suggested_team"]
        
        # Use company config to suggest owner based on action description
        return self.config.suggest_owner_team(action["description"])
    
    def _extract_timeline(self, action: Dict, content: str) -> Dict:
        """Extract timeline information from action and content"""
        
        timeline_info = {
            "explicit_deadline": None,
            "extracted_timeline": None,
            "urgency_level": "medium",
            "days_available": None
        }
        
        # Look for explicit dates and timelines
        date_patterns = [
            r'by\s+(\d{1,2}[/-]\d{1,2}[/-]\d{4})',
            r'within\s+(\d+)\s+(days?|months?|weeks?)',
            r'before\s+(\d{1,2}[/-]\d{1,2}[/-]\d{4})',
            r'(\d+)\s+(days?|months?)\s+from',
            r'immediate|immediately|forthwith|urgent'
        ]
        
        action_text = f"{action['description']} {content}".lower()
        
        for pattern in date_patterns:
            match = re.search(pattern, action_text, re.IGNORECASE)
            if match:
                timeline_info["extracted_timeline"] = match.group(0)
                
                # Calculate urgency based on timeline
                if "immediate" in match.group(0) or "urgent" in match.group(0):
                    timeline_info["urgency_level"] = "high"
                    timeline_info["days_available"] = 1
                elif "days" in match.group(0):
                    try:
                        days = int(re.search(r'(\d+)', match.group(0)).group(1))
                        timeline_info["days_available"] = days
                        if days <= 7:
                            timeline_info["urgency_level"] = "high"
                        elif days <= 30:
                            timeline_info["urgency_level"] = "medium"
                        else:
                            timeline_info["urgency_level"] = "low"
                    except:
                        pass
                break
        
        return timeline_info
    
    def _assess_action_risk(self, action: Dict, content: str, timeline: Dict) -> Dict:
        """Assess risk associated with the action item"""
        
        risk_assessment = {
            "overall_risk": "medium",
            "monetary_risk": "low",
            "time_risk": "medium", 
            "complexity_risk": "medium",
            "risk_factors": []
        }
        
        action_text = f"{action['description']} {content}".lower()
        
        # 1. Assess Monetary Risk
        monetary_patterns = [
            r'penalty.*?(\d+).*?(crore|lakh)',
            r'fine.*?(\d+).*?(crore|lakh)',
            r'rs\.?\s*(\d+)',
            r'inr\s*(\d+)'
        ]
        
        for pattern in monetary_patterns:
            match = re.search(pattern, action_text, re.IGNORECASE)
            if match:
                try:
                    amount = int(match.group(1))
                    unit = match.group(2).lower() if len(match.groups()) > 1 else "rupees"
                    
                    if unit == "crore":
                        amount_inr = amount * 10000000
                    elif unit == "lakh":
                        amount_inr = amount * 100000
                    else:
                        amount_inr = amount
                    
                    if amount_inr >= self.config.RISK_THRESHOLDS["monetary"]["high"]:
                        risk_assessment["monetary_risk"] = "high"
                        risk_assessment["risk_factors"].append(f"High monetary penalty: ₹{amount} {unit}")
                    elif amount_inr >= self.config.RISK_THRESHOLDS["monetary"]["medium"]:
                        risk_assessment["monetary_risk"] = "medium"
                        risk_assessment["risk_factors"].append(f"Medium monetary penalty: ₹{amount} {unit}")
                    
                except:
                    pass
                break
        
        # 2. Assess Time Risk
        if timeline["days_available"]:
            if timeline["days_available"] <= self.config.RISK_THRESHOLDS["time_urgency"]["high"]:
                risk_assessment["time_risk"] = "high"
                risk_assessment["risk_factors"].append(f"Urgent timeline: {timeline['days_available']} days")
            elif timeline["days_available"] <= self.config.RISK_THRESHOLDS["time_urgency"]["medium"]:
                risk_assessment["time_risk"] = "medium"
        
        # 3. Assess Complexity Risk
        high_complexity_indicators = self.config.RISK_THRESHOLDS["complexity"]["high"]
        medium_complexity_indicators = self.config.RISK_THRESHOLDS["complexity"]["medium"]
        
        if any(indicator in action_text for indicator in high_complexity_indicators):
            risk_assessment["complexity_risk"] = "high"
            risk_assessment["risk_factors"].append("High complexity implementation required")
        elif any(indicator in action_text for indicator in medium_complexity_indicators):
            risk_assessment["complexity_risk"] = "medium"
        
        # 4. Calculate Overall Risk
        risk_scores = {
            "high": 3,
            "medium": 2, 
            "low": 1
        }
        
        total_score = (
            risk_scores[risk_assessment["monetary_risk"]] +
            risk_scores[risk_assessment["time_risk"]] +
            risk_scores[risk_assessment["complexity_risk"]]
        )
        
        if total_score >= 8:
            risk_assessment["overall_risk"] = "high"
        elif total_score >= 6:
            risk_assessment["overall_risk"] = "medium"
        else:
            risk_assessment["overall_risk"] = "low"
        
        return risk_assessment
    
    def _generate_action_id(self, action: Dict, title: str) -> str:
        """Generate unique ID for action item"""
        import hashlib
        
        # Create hash from action description and title
        content_hash = hashlib.md5(f"{action['description']}{title}".encode()).hexdigest()[:8]
        timestamp = datetime.now().strftime("%Y%m%d")
        
        return f"ACT_{timestamp}_{content_hash}"
    
    def update_action_status(self, action_id: str, new_status: str, notes: str = "") -> bool:
        """Update the status of an action item"""
        
        valid_statuses = ["Pending", "In Progress", "Completed"]
        if new_status not in valid_statuses:
            return False
        
        # This would typically update the database
        # For now, we'll return success
        return True
    
    def get_action_items_by_status(self, status: str) -> List[Dict]:
        """Get action items filtered by status"""
        # This would typically query the database
        # Implementation depends on database structure
        pass
    
    def get_action_items_by_team(self, team: str) -> List[Dict]:
        """Get action items assigned to a specific team"""
        # This would typically query the database
        pass
