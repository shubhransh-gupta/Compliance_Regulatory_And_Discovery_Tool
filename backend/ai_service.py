"""
AI-powered analysis service using OpenAI
"""
import requests
import json
from .config import Config
from .company_config import NaviCompanyConfig
from .action_item_manager import ActionItemManager
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

class AIService:
    def __init__(self):
        self.api_key = Config.OPENAI_API_KEY
        self.model = Config.OPENAI_MODEL
        self.max_tokens = Config.OPENAI_MAX_TOKENS
        self.temperature = Config.OPENAI_TEMPERATURE
        self.max_content_length = Config.MAX_CONTENT_LENGTH
        self.min_content_length = Config.MIN_CONTENT_LENGTH
        self.api_url = "https://api.openai.com/v1/chat/completions"
        
        # Initialize Gemini
        self.gemini_api_key = Config.GEMINI_API_KEY
        self.gemini_model = Config.GEMINI_MODEL
        self.use_gemini_fallback = Config.USE_GEMINI_FALLBACK
        self.gemini_client = None
        
        if GEMINI_AVAILABLE and self.gemini_api_key:
            try:
                print(f"Initializing Gemini with model: {self.gemini_model}")
                genai.configure(api_key=self.gemini_api_key)
                # Set safety settings to be more permissive for regulatory content
                safety_settings = [
                    {
                        "category": "HARM_CATEGORY_HARASSMENT",
                        "threshold": "BLOCK_NONE"
                    },
                    {
                        "category": "HARM_CATEGORY_HATE_SPEECH",
                        "threshold": "BLOCK_NONE"
                    },
                    {
                        "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                        "threshold": "BLOCK_NONE"
                    },
                    {
                        "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                        "threshold": "BLOCK_NONE"
                    },
                ]
                
                generation_config = {
                    "temperature": 0.2,
                    "top_p": 0.95,
                    "top_k": 64,
                    "max_output_tokens": 1024,
                    "response_mime_type": "text/plain",
                }
                
                self.gemini_client = genai.GenerativeModel(
                    model_name=self.gemini_model,
                    generation_config=generation_config,
                    safety_settings=safety_settings
                )
                print("✅ Gemini client initialized successfully")
            except Exception as e:
                print(f"❌ Failed to initialize Gemini: {e}")
                self.gemini_client = None
        
        # Initialize PRD components
        self.company_config = NaviCompanyConfig()
        self.action_manager = ActionItemManager()
    
    def generate_summary_and_actions(self, content, title=""):
        """Generate summary and actionable insights using OpenAI"""
        if not content or len(content) < 50:
            return "Summary not available - insufficient content.", "No specific actions required.", "Medium", "Medium", "Medium", ""
        
        # Prepare content for OpenAI (limit to avoid token limits)
        content_preview = content[:self.max_content_length] if len(content) > self.max_content_length else content
        
        # Check if OpenAI API key is available
        if not self.api_key:
            if self.use_gemini_fallback and self.gemini_client:
                print("OpenAI API key not found, trying Gemini...")
                return self._generate_gemini_summary_and_actions(content, title)
            else:
                print("No AI APIs available, using fallback summary generation")
                return self._generate_fallback_summary(content, title), self._generate_fallback_actions(content, title), "Medium", "Medium", "Medium", ""
        
        # Try using OpenAI API
        try:
            
            prompt = f"""
            Analyze this regulatory circular/notification and provide a comprehensive analysis:
            
            Title: {title}
            Content: {content_preview}
            
            Please provide:
            1. SUMMARY: A concise 3-4 bullet point summary of the key regulatory changes and their implications
            2. ACTIONS: Specific actionable steps organizations should take for compliance, with clear ownership and timeline recommendations
            3. RISK ASSESSMENT: Evaluate the monetary impact, implementation complexity, and urgency of compliance
            4. BUSINESS IMPACT: Identify which business lines or departments are most affected
            
            Format your response as:
            SUMMARY:
            • [point 1]
            • [point 2]
            • [point 3]
            
            ACTIONS:
            • [action 1 with recommended owner and timeline]
            • [action 2 with recommended owner and timeline]
            • [action 3 with recommended owner and timeline]
            
            RISK ASSESSMENT:
            • Monetary Impact: [High/Medium/Low with brief justification]
            • Implementation Complexity: [High/Medium/Low with brief justification]
            • Urgency: [High/Medium/Low with brief justification]
            
            BUSINESS IMPACT:
            • [affected business line/department 1]
            • [affected business line/department 2]
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a regulatory compliance expert specializing in financial regulations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "You are a regulatory compliance expert analyzing financial circulars from RBI and SEBI. Provide clear, actionable insights in simple language."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": self.max_tokens,
                "temperature": self.temperature
            }
            
            response = requests.post(self.api_url, headers=headers, json=data, timeout=30)
            
            if response.status_code == 200:
                response_data = response.json()
                ai_response = response_data['choices'][0]['message']['content']
            else:
                raise Exception(f"OpenAI API error: {response.status_code} - {response.text}")
            
            # Parse the response to separate summary and actions
            try:
                # Extract summary, actions, risk assessment, and business impact
                summary = ""
                actions = ""
                risk_assessment = ""
                business_impact = ""
                
                if "SUMMARY:" in ai_response:
                    summary_start = ai_response.find("SUMMARY:")
                    actions_start = ai_response.find("ACTIONS:")
                    
                    if actions_start > summary_start:
                        summary = ai_response[summary_start + len("SUMMARY:"):actions_start].strip()
                    else:
                        summary = ai_response[summary_start + len("SUMMARY:"):].strip()
                
                if "ACTIONS:" in ai_response:
                    actions_start = ai_response.find("ACTIONS:")
                    risk_start = ai_response.find("RISK ASSESSMENT:")
                    
                    if risk_start > actions_start:
                        actions = ai_response[actions_start + len("ACTIONS:"):risk_start].strip()
                    else:
                        actions = ai_response[actions_start + len("ACTIONS:"):].strip()
                
                if "RISK ASSESSMENT:" in ai_response:
                    risk_start = ai_response.find("RISK ASSESSMENT:")
                    impact_start = ai_response.find("BUSINESS IMPACT:")
                    
                    if impact_start > risk_start:
                        risk_assessment = ai_response[risk_start + len("RISK ASSESSMENT:"):impact_start].strip()
                    else:
                        risk_assessment = ai_response[risk_start + len("RISK ASSESSMENT:"):].strip()
                
                if "BUSINESS IMPACT:" in ai_response:
                    impact_start = ai_response.find("BUSINESS IMPACT:")
                    business_impact = ai_response[impact_start + len("BUSINESS IMPACT:"):].strip()
                
                # Extract risk levels from risk assessment
                monetary_impact = "Medium"
                complexity = "Medium"
                urgency = "Medium"
                
                if "Monetary Impact:" in risk_assessment:
                    if "High" in risk_assessment.split("Monetary Impact:")[1].split("\n")[0]:
                        monetary_impact = "High"
                    elif "Low" in risk_assessment.split("Monetary Impact:")[1].split("\n")[0]:
                        monetary_impact = "Low"
                
                if "Implementation Complexity:" in risk_assessment:
                    if "High" in risk_assessment.split("Implementation Complexity:")[1].split("\n")[0]:
                        complexity = "High"
                    elif "Low" in risk_assessment.split("Implementation Complexity:")[1].split("\n")[0]:
                        complexity = "Low"
                
                if "Urgency:" in risk_assessment:
                    if "High" in risk_assessment.split("Urgency:")[1].split("\n")[0]:
                        urgency = "High"
                    elif "Low" in risk_assessment.split("Urgency:")[1].split("\n")[0]:
                        urgency = "Low"
                
                return summary, actions, monetary_impact, complexity, urgency, business_impact
            except Exception as e:
                print(f"Error parsing OpenAI response: {e}")
                # Try Gemini as fallback if available
                if self.use_gemini_fallback and self.gemini_client:
                    print("Trying Gemini as fallback...")
                    try:
                        # Add a timeout for Gemini API call
                        import threading
                        import time
                        
                        result = [None]
                        error = [None]
                        
                        def gemini_call():
                            try:
                                result[0] = self._generate_gemini_summary_and_actions(content, title)
                            except Exception as e:
                                error[0] = str(e)
                        
                        # Start Gemini API call in a thread with timeout
                        gemini_thread = threading.Thread(target=gemini_call)
                        gemini_thread.daemon = True
                        gemini_thread.start()
                        
                        # Wait for max 15 seconds
                        gemini_thread.join(timeout=15)
                        
                        if result[0] is not None:
                            print("✅ Successfully used Gemini as fallback")
                            return result[0]
                        else:
                            if error[0]:
                                print(f"Gemini also failed: {error[0]}")
                            else:
                                print("Gemini timed out after 15 seconds")
                    except Exception as e:
                        print(f"Error using Gemini fallback: {e}")
                
                # If all else fails, use the fallback summary generation
                return self._generate_fallback_summary(content, title), self._generate_fallback_actions(content, title), "Medium", "Medium", "Medium", ""
        except Exception as e:
            print(f"Error in OpenAI API: {e}")
            # Final fallback
            print("Using rule-based fallback")
            return self._generate_fallback_summary(content, title), self._generate_fallback_actions(content, title), "Medium", "Medium", "Medium", ""
    
    def _generate_gemini_summary_and_actions(self, content, title=""):
        """Generate summary and actions using Google Gemini (Free)"""
        if not self.gemini_client:
            raise Exception("Gemini client not initialized")
        
        # Prepare content for Gemini
        content_preview = content[:self.max_content_length] if len(content) > self.max_content_length else content
        
        prompt = f"""
Analyze this regulatory circular/notification and provide:

Title: {title}
Content: {content_preview}

Please provide:
1. SUMMARY: A concise 3-4 bullet point summary in simple language of the key regulatory changes
2. ACTIONS: Specific actionable steps organizations should take for compliance

Format your response as:
SUMMARY:
• [point 1]
• [point 2]
• [point 3]

ACTIONS:
• [action 1]
• [action 2]
• [action 3]
"""
        
        try:
            print(f"🤖 Calling Gemini API for: {title[:50]}...")
            # Set a timeout for the Gemini API call
            import time
            start_time = time.time()
            
            # Make the API call with timeout handling
            response = self.gemini_client.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.2,
                    "max_output_tokens": 1024,
                    "response_mime_type": "text/plain"
                }
            )
            
            # Check if we got a valid response
            if not hasattr(response, 'text'):
                print("⚠️ Gemini returned invalid response format")
                raise Exception("Invalid Gemini response format")
                
            ai_response = response.text
            print(f"✅ Gemini response received in {time.time() - start_time:.2f} seconds")
            
            # Parse the response to separate summary and actions
            if "SUMMARY:" in ai_response and "ACTIONS:" in ai_response:
                parts = ai_response.split("ACTIONS:")
                summary_part = parts[0].replace("SUMMARY:", "").strip()
                actions_part = parts[1].strip()
                
                return summary_part, actions_part
            else:
                # If parsing fails, return the whole response split
                lines = ai_response.split('\n')
                summary_lines = [line for line in lines[:len(lines)//2] if line.strip()]
                action_lines = [line for line in lines[len(lines)//2:] if line.strip()]
                
                return '\n'.join(summary_lines), '\n'.join(action_lines)
                
        except Exception as e:
            print(f"❌ Gemini API error: {str(e)[:200]}")
            raise Exception(f"Gemini API error: {str(e)[:200]}")
    
    def _generate_fallback_summary(self, content, title=""):
        """Enhanced fallback summary generation with better content analysis"""
        if not content or len(content) < 50:
            return "Summary not available - insufficient content."
        
        # Clean and prepare content
        content_clean = content.replace('\n', ' ').replace('\r', ' ').strip()
        sentences = [s.strip() for s in content_clean.split('.') if len(s.strip()) > 20]
        
        # Enhanced keywords for better regulatory content detection
        critical_keywords = {
            'regulatory': ['circular', 'notification', 'guideline', 'framework', 'regulation', 'directive', 'master direction'],
            'compliance': ['compliance', 'mandatory', 'required', 'must', 'shall', 'obligation', 'binding'],
            'financial': ['penalty', 'fine', 'crore', 'lakh', 'rupees', 'capital', 'reserve', 'provision'],
            'timeline': ['deadline', 'timeline', 'date', 'period', 'immediate', 'forthwith', 'within'],
            'action': ['implement', 'establish', 'ensure', 'maintain', 'report', 'submit', 'comply'],
            'risk': ['risk', 'violation', 'non-compliance', 'breach', 'default', 'failure']
        }
        
        # Score sentences based on keyword relevance
        scored_sentences = []
        for sentence in sentences[:15]:  # Analyze first 15 sentences
            score = 0
            sentence_lower = sentence.lower()
            
            # Score based on keyword categories
            for category, keywords in critical_keywords.items():
                for keyword in keywords:
                    if keyword in sentence_lower:
                        if category in ['regulatory', 'compliance']:
                            score += 3  # Higher weight for regulatory content
                        elif category in ['financial', 'timeline']:
                            score += 2  # Medium weight for financial/time info
                        else:
                            score += 1  # Lower weight for other keywords
            
            # Bonus for sentences with numbers (often important)
            import re
            if re.search(r'\d+', sentence):
                score += 1
            
            # Penalty for very long sentences (likely less important)
            if len(sentence) > 300:
                score -= 1
            
            if score > 0 and len(sentence) > 30:
                scored_sentences.append((score, sentence))
        
        # Sort by score and take top sentences
        scored_sentences.sort(key=lambda x: x[0], reverse=True)
        top_sentences = [sentence for score, sentence in scored_sentences[:4]]
        
        # If no scored sentences, fall back to first meaningful sentences
        if not top_sentences:
            top_sentences = [s for s in sentences[:3] if len(s) > 30]
        
        # Format as professional bullet points
        summary_points = []
        for sentence in top_sentences:
            if sentence:
                # Clean and format sentence
                sentence = sentence.strip()
                if sentence.endswith(','):
                    sentence = sentence[:-1]
                
                # Ensure proper capitalization
                sentence = sentence[0].upper() + sentence[1:] if sentence else sentence
                
                # Add bullet point
                if not sentence.startswith('•'):
                    sentence = f"• {sentence}"
                
                summary_points.append(sentence)
        
        # Fallback if no good content found
        if not summary_points:
            if title and len(title) > 10:
                return f"• {title}\n• Please refer to the full document for detailed information\n• Compliance team should review this regulatory update"
            else:
                return "• Regulatory document requires detailed review\n• Content analysis could not extract key points\n• Manual review recommended for compliance assessment"
        
        return "\n".join(summary_points)
    
    def _generate_fallback_actions(self, content, title=""):
        """Generate actionable insights using keyword analysis"""
        if not content:
            return "• Review the document thoroughly\n• Consult with compliance team\n• Assess impact on current processes"
        
        actions = []
        text_lower = content.lower()
        
        # Compliance-related actions
        if any(word in text_lower for word in ['compliance', 'mandatory', 'required', 'must']):
            actions.append("• Review current compliance procedures and update as necessary")
        
        # Reporting-related actions
        if any(word in text_lower for word in ['report', 'reporting', 'submission', 'filing']):
            actions.append("• Update reporting templates and submission processes")
        
        # Timeline-related actions
        if any(word in text_lower for word in ['deadline', 'date', 'timeline', 'period']):
            actions.append("• Mark important dates in compliance calendar")
        
        # Training-related actions
        if any(word in text_lower for word in ['training', 'awareness', 'education']):
            actions.append("• Conduct staff training on new requirements")
        
        # System/process changes
        if any(word in text_lower for word in ['system', 'process', 'procedure', 'framework']):
            actions.append("• Assess and update internal systems and processes")
        
        # Risk management
        if any(word in text_lower for word in ['risk', 'penalty', 'fine', 'violation']):
            actions.append("• Conduct risk assessment and implement mitigation measures")
        
        # Default actions if none detected
        if not actions:
            actions = [
                "• Review the document thoroughly with legal/compliance team",
                "• Assess impact on current business operations",
                "• Implement necessary changes within specified timelines"
            ]
        
        return "\n".join(actions[:4])  # Limit to 4 actions
    
    def analyze_severity_and_risk(self, circular, ai_risk_factor=None):
        """Analyze circular for severity and risk factors"""
        content = circular.get('content', '').lower()
        title = circular.get('title', '').lower()
        
        # Initialize scores
        severity_score = 0
        risk_score = 0
        
        # High severity keywords
        high_severity_keywords = [
            'penalty', 'fine', 'violation', 'non-compliance', 'mandatory', 'immediate',
            'suspend', 'revoke', 'cancel', 'cease', 'stop', 'prohibition', 'ban',
            'enforcement', 'action', 'legal', 'prosecution'
        ]
        
        # Medium severity keywords
        medium_severity_keywords = [
            'compliance', 'requirement', 'obligation', 'must', 'shall', 'directive',
            'guideline', 'framework', 'procedure', 'process', 'reporting', 'disclosure'
        ]
        
        # Risk keywords
        risk_keywords = [
            'risk', 'capital', 'liquidity', 'credit', 'operational', 'market',
            'systemic', 'prudential', 'basel', 'exposure', 'limit'
        ]
        
        # Calculate severity score
        for keyword in high_severity_keywords:
            if keyword in content or keyword in title:
                severity_score += 3
        
        for keyword in medium_severity_keywords:
            if keyword in content or keyword in title:
                severity_score += 1
        
        # Use AI risk assessment if available for severity determination
        if ai_risk_factor:
            if ('monetary_impact' in ai_risk_factor and ai_risk_factor['monetary_impact'] == 'High') or \
               ('urgency' in ai_risk_factor and ai_risk_factor['urgency'] == 'High') or \
               ('implementation_complexity' in ai_risk_factor and ai_risk_factor['implementation_complexity'] == 'High'):
                severity = 'High'
            elif ('monetary_impact' in ai_risk_factor and ai_risk_factor['monetary_impact'] == 'Medium') or \
                 ('urgency' in ai_risk_factor and ai_risk_factor['urgency'] == 'Medium') or \
                 ('implementation_complexity' in ai_risk_factor and ai_risk_factor['implementation_complexity'] == 'Medium'):
                severity = 'Medium'
            else:
                severity = 'Low'
        else:
            # Fallback to traditional scoring
            if severity_score >= 6:
                severity = 'High'
            elif severity_score >= 3:
                severity = 'Medium'
            else:
                severity = 'Low'
        
        # Determine risk factor type (Monetary or Time-based)
        monetary_keywords = [
            'penalty', 'fine', 'crore', 'lakh', 'rupees', 'rs.', 'cost', 'fee', 
            'charge', 'amount', 'capital', 'loss', 'financial', 'monetary'
        ]
        
        time_keywords = [
            'deadline', 'timeline', 'date', 'period', 'days', 'months', 'years',
            'immediate', 'urgent', 'schedule', 'time', 'duration', 'delay'
        ]
        
        # Check for monetary risk indicators
        monetary_risk = any(keyword in content or keyword in title for keyword in monetary_keywords)
        time_risk = any(keyword in content or keyword in title for keyword in time_keywords)
        
        # Determine primary risk type
        if monetary_risk and time_risk:
            if severity_score >= 6:
                risk_factor = 'High Monetary'
            elif severity_score >= 3:
                risk_factor = 'Time Critical'
            else:
                risk_factor = 'Moderate'
        elif monetary_risk:
            # Extract monetary amount if possible
            import re
            amount_match = re.search(r'(\d+)\s*(crore|lakh)', content + title)
            if amount_match:
                amount = int(amount_match.group(1))
                if amount >= 10:
                    risk_factor = 'High Monetary'
                elif amount >= 1:
                    risk_factor = 'Med Monetary'
                else:
                    risk_factor = 'Low Monetary'
            else:
                risk_factor = 'Monetary'
        elif time_risk:
            # Check for urgency indicators
            urgent_keywords = ['immediate', 'urgent', 'asap', 'forthwith']
            if any(keyword in content or keyword in title for keyword in urgent_keywords):
                risk_factor = 'Time Critical'
            else:
                risk_factor = 'Time Bound'
        else:
            # Use AI risk assessment if available, otherwise fallback to general assessment
            if ai_risk_factor and 'monetary_impact' in ai_risk_factor:
                if ai_risk_factor['monetary_impact'] == 'High':
                    risk_factor = 'High Monetary'
                elif ai_risk_factor['monetary_impact'] == 'Medium':
                    risk_factor = 'Med Monetary'
                else:
                    risk_factor = 'Low Monetary'
            elif ai_risk_factor and 'urgency' in ai_risk_factor:
                if ai_risk_factor['urgency'] == 'High':
                    risk_factor = 'Time Critical'
                elif ai_risk_factor['urgency'] == 'Medium':
                    risk_factor = 'Time Bound'
                else:
                    risk_factor = 'Low'
            else:
                # Fallback to general risk assessment
                if risk_score >= 4:
                    risk_factor = 'High'
                elif risk_score >= 2:
                    risk_factor = 'Medium'
                else:
                    risk_factor = 'Low'
        
        # Identify affected business lines
        business_sectors = {
            'banking': ['bank', 'deposit', 'loan', 'credit', 'branch'],
            'securities': ['securities', 'trading', 'broker', 'exchange', 'market'],
            'insurance': ['insurance', 'policy', 'premium', 'claim'],
            'mutual_funds': ['mutual fund', 'amc', 'scheme', 'nav'],
            'payments': ['payment', 'digital', 'wallet', 'upi', 'card'],
            'nbfc': ['nbfc', 'non-banking', 'finance company']
        }
        
        # Use AI business impact if available
        ai_affected_sectors = []
        if ai_risk_factor and 'business_impact' in ai_risk_factor and ai_risk_factor['business_impact']:
            # Extract business lines from AI analysis
            business_impact = ai_risk_factor['business_impact'].lower()
            for sector, keywords in business_sectors.items():
                if sector in business_impact or any(keyword in business_impact for keyword in keywords):
        for sector, keywords in business_sectors.items():
            if sector in business_impact or any(keyword in business_impact for keyword in keywords):
                ai_affected_sectors.append(sector)
        
    affected_sectors = []
    for sector, keywords in business_sectors.items():
        if any(keyword in content for keyword in keywords):
            affected_sectors.append(sector)
        
    # Combine with AI-detected sectors if available
    if ai_affected_sectors:
        # Prioritize AI-detected sectors but keep traditional ones too
        combined_sectors = list(set(ai_affected_sectors + affected_sectors))
        affected_sectors = combined_sectors
        # 1. Check relevance to Navi's business
        is_relevant = self.company_config.is_relevant_to_navi(
            circular_data.get('title', ''), 
            circular_data.get('content', '')
        )
        
        if not is_relevant:
            return None  # Skip irrelevant circulars
        
        # 2. Extract key information (PRD Section 6.3)
        key_info = self._extract_key_information(circular_data)
        
        # 3. Generate enhanced summary, actions, and risk assessment
        summary, actions, monetary_impact, complexity, urgency, business_impact = self.generate_summary_and_actions(
            circular_data.get('content', ''), 
            circular_data.get('title', '')
        )
        
        # Update risk assessment based on AI analysis
        if monetary_impact and complexity and urgency:
            # Convert AI risk assessment to our risk factor format
            ai_risk_factor = {
                'monetary_impact': monetary_impact,
                'implementation_complexity': complexity,
                'urgency': urgency,
                'business_impact': business_impact
            }
        
        # 4. Analyze severity and risk with Navi-specific context
        severity, risk_factor, affected_sectors = self.analyze_severity_and_risk(circular_data, ai_risk_factor if 'ai_risk_factor' in locals() else None)
        
        # 5. Extract action items using Action Item Manager
        action_items = self.action_manager.extract_action_items(
            circular_data.get('content', ''),
            circular_data.get('title', '')
        )
        
        # 6. Calculate relevance score
        relevance_score = self.company_config.get_relevant_keywords_for_content(
            f"{circular_data.get('title', '')} {circular_data.get('content', '')}".lower()
        )
        
        # 7. Prepare enhanced circular data
        enhanced_circular = {
            **circular_data,
            'summary': summary,
            'actions': actions,
            'severity': severity,
            'risk_factor': risk_factor,
            'affected_lines': ', '.join(affected_sectors),
            'relevance_score': relevance_score,
            'regulator': self._identify_regulator(circular_data.get('source', '')),
            'effective_date': key_info.get('effective_date'),
            'applicability': key_info.get('applicability'),
            'penalties': key_info.get('penalties'),
            'prescribed_timeline': key_info.get('prescribed_timeline'),
            'verbatim_clauses': key_info.get('verbatim_clauses'),
            'key_information': str(key_info)
        }
        
        return {
            'circular': enhanced_circular,
            'action_items': action_items,
            'relevance_score': relevance_score
        }
    
    def _extract_key_information(self, circular_data):
        """Extract key information as per PRD Section 6.3"""
        content = circular_data.get('content', '').lower()
        title = circular_data.get('title', '').lower()
        
        key_info = {
            'applicability': self._extract_applicability(content, title),
            'new_requirements': self._extract_new_requirements(content),
            'penalties': self._extract_penalties(content),
            'prescribed_timeline': self._extract_prescribed_timeline(content),
            'effective_date': self._extract_effective_date(content),
            'verbatim_clauses': self._extract_verbatim_clauses(circular_data.get('content', ''))
        }
        
        return key_info
    
    def _extract_applicability(self, content, title):
        """Extract who/what the circular applies to"""
        applicability_patterns = [
            r'(applies to|applicable to|shall apply to)\s+([^.]{20,100})',
            r'(all\s+(?:banks|nbfcs|entities|companies))([^.]{0,50})',
            r'(this\s+(?:circular|direction|notification))\s+(?:is\s+)?(?:applicable\s+to|applies\s+to)\s+([^.]{20,100})'
        ]
        
        for pattern in applicability_patterns:
            import re
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(0).strip()
        
        # Check for Navi-specific applicability
        if any(term in content for term in ['nbfc', 'non-banking financial company', 'lending']):
            return 'NBFCs and Digital Lending Companies'
        
        return 'General Applicability'
    
    def _extract_new_requirements(self, content):
        """Extract new compliance requirements"""
        requirement_patterns = [
            r'(must|shall|required to|need to)\s+([^.]{20,150})',
            r'(new\s+requirement|additional\s+requirement)([^.]{20,150})',
            r'(compliance\s+with)\s+([^.]{20,150})'
        ]
        
        requirements = []
        for pattern in requirement_patterns:
            import re
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                req = match.group(0).strip()
                if len(req) > 20 and req not in requirements:
                    requirements.append(req)
        
        return requirements[:5]  # Limit to top 5
    
    def _extract_penalties(self, content):
        """Extract penalty information"""
        penalty_patterns = [
            r'(penalty|fine|punishment).*?(\d+).*?(crore|lakh|rupees)',
            r'(non-compliance.*?penalty)([^.]{20,100})',
            r'(violation.*?fine)([^.]{20,100})'
        ]
        
        penalties = []
        for pattern in penalty_patterns:
            import re
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                penalty = match.group(0).strip()
                if penalty not in penalties:
                    penalties.append(penalty)
        
        return penalties[:3]  # Limit to top 3
    
    def _extract_prescribed_timeline(self, content):
        """Extract prescribed timelines"""
        timeline_patterns = [
            r'(within|by|before)\s+(\d+)\s+(days?|months?|weeks?)',
            r'(deadline|due date).*?(\d{1,2}[/-]\d{1,2}[/-]\d{4})',
            r'(immediate|immediately|forthwith|urgent)'
        ]
        
        timelines = []
        for pattern in timeline_patterns:
            import re
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                timeline = match.group(0).strip()
                if timeline not in timelines:
                    timelines.append(timeline)
        
        return timelines[:3]  # Limit to top 3
    
    def _extract_effective_date(self, content):
        """Extract effective date"""
        date_patterns = [
            r'(effective\s+from|comes\s+into\s+effect|shall\s+come\s+into\s+force).*?(\d{1,2}[/-]\d{1,2}[/-]\d{4})',
            r'(with\s+effect\s+from)\s+(\d{1,2}[/-]\d{1,2}[/-]\d{4})'
        ]
        
        for pattern in date_patterns:
            import re
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(0).strip()
        
        return None
    
    def _extract_verbatim_clauses(self, content):
        """Extract important verbatim clauses"""
        # Look for numbered clauses or important statements
        clause_patterns = [
            r'\d+\.\s+([^\n]{50,200})',  # Numbered clauses
            r'(It is hereby clarified that[^.]{50,200})',  # Clarifications
            r'(All\s+(?:banks|NBFCs|entities)[^.]{50,200})'  # Instructions to entities
        ]
        
        clauses = []
        for pattern in clause_patterns:
            import re
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                clause = match.group(0).strip()
                if len(clause) > 50 and clause not in clauses:
                    clauses.append(clause)
        
        return clauses[:5]  # Limit to top 5 clauses
    
    def _identify_regulator(self, source):
        """Identify the regulator from source"""
        source_lower = source.lower()
        
        if 'rbi' in source_lower or 'reserve bank' in source_lower:
            return 'RBI'
        elif 'sebi' in source_lower:
            return 'SEBI'
        elif 'irdai' in source_lower:
            return 'IRDAI'
        elif 'npci' in source_lower:
            return 'NPCI'
        else:
            return 'Unknown'
