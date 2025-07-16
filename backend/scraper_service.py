"""
Web scraping service for regulatory websites
"""
import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime
from urllib.parse import urljoin, urlparse
import PyPDF2
import io
from .config import Config
import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image
from .ai_service import AIService

class ScraperService:
    def __init__(self):
        self.headers = {
            'User-Agent': Config.USER_AGENT
        }
        self.timeout = Config.REQUEST_TIMEOUT
        self.rbi_start_id = Config.RBI_START_ID
        self.rbi_end_id = Config.RBI_END_ID
        self.rbi_fallback_id = Config.RBI_FALLBACK_ID
        self.ai_service = AIService()
    
    def extract_text_from_pdf(self, pdf_url):
        """Extract text content from PDF URL"""
        try:
            response = requests.get(pdf_url, headers=self.headers, timeout=self.timeout)
            
            if response.status_code == 200:
                pdf_file = io.BytesIO(response.content)
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                return text.strip()
        except Exception as e:
            print(f"Error extracting PDF text from {pdf_url}: {e}")
        return ""
    
    def find_latest_rbi_id(self):
        """Find the latest valid RBI notification ID by checking backwards from a high number"""
        # Start from a reasonable high number and check backwards
        for test_id in range(self.rbi_start_id, self.rbi_end_id, -1):
            try:
                test_url = f"https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id={test_id}&Mode=0"
                response = requests.get(test_url, headers=self.headers, timeout=10)
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    title_elem = soup.find('title')
                    
                    if title_elem and 'notification' in title_elem.get_text().lower():
                        print(f"Found latest valid RBI ID: {test_id}")
                        return test_id
                        
            except Exception as e:
                continue
        
        # Fallback to known working ID
        print(f"Using fallback RBI ID: {self.rbi_fallback_id}")
        return self.rbi_fallback_id
    
    def scrape_sebi_circulars(self):
        """Scrape SEBI circulars from multiple sources"""
        circulars = []
        
        # Source 1: SEBI What's New/News Listing
        try:
            url = "https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListingAll=yes"
            print(f"Scraping SEBI news from: {url}")
            
            response = requests.get(url, headers=self.headers, timeout=30)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for circular links in the news listing
            links = soup.find_all('a', href=True)
            
            for link in links[:25]:  # Get recent items
                try:
                    href = link.get('href')
                    title = link.get_text(strip=True)
                    
                    # Filter for circulars and important regulatory documents
                    if (href and title and len(title) > 15 and
                        any(keyword in title.lower() for keyword in 
                            ['circular', 'notification', 'guideline', 'framework', 'regulation', 
                             'advisory', 'master direction', 'faq', 'amendment', 'compliance'])):
                        
                        full_url = urljoin(url, href) if not href.startswith('http') else href
                        
                        # Extract date from URL or title if possible
                        date_str = ""
                        date_match = re.search(r'(\d{1,2}[-/]\d{1,2}[-/]\d{4}|\d{4}[-/]\d{1,2}[-/]\d{1,2})', href + title)
                        if date_match:
                            date_str = date_match.group(1)
                        else:
                            # Try to extract from URL path
                            url_date_match = re.search(r'/(\w{3}-\d{4})/', href)
                            if url_date_match:
                                date_str = url_date_match.group(1)
                            else:
                                date_str = datetime.now().strftime('%Y-%m-%d')
                        
                        # Try to extract PDF content if it's a PDF link
                        content = ""
                        if href.endswith('.pdf'):
                            content = self.extract_text_from_pdf(full_url)
                        
                        circulars.append({
                            'title': title,
                            'date': date_str,
                            'url': full_url,
                            'source': 'SEBI',
                            'content': content
                        })
                        print(f"Found SEBI document: {title[:50]}...")
                        
                except Exception as e:
                    print(f"Error processing SEBI link: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error scraping SEBI news: {e}")
        
        # Source 2: Try SEBI homepage for additional links
        try:
            homepage_url = "https://www.sebi.gov.in/"
            print(f"Scraping SEBI homepage for additional links: {homepage_url}")
            
            response = requests.get(homepage_url, headers=self.headers, timeout=30)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for regulatory document links on homepage
            links = soup.find_all('a', href=True)
            for link in links[:20]:
                try:
                    href = link.get('href')
                    title = link.get_text(strip=True)
                    
                    if (href and title and len(title) > 15 and 
                        any(keyword in title.lower() for keyword in 
                            ['circular', 'notification', 'guideline', 'framework', 'faq', 'advisory']) and
                        not any(skip in href.lower() for skip in ['javascript', 'mailto', '#'])):
                        
                        full_url = urljoin(homepage_url, href) if not href.startswith('http') else href
                        
                        # Skip if already found
                        if any(c['url'] == full_url for c in circulars):
                            continue
                        
                        # Extract date
                        date_str = datetime.now().strftime('%Y-%m-%d')
                        
                        # Try to extract PDF content
                        content = ""
                        if href.endswith('.pdf'):
                            content = self.extract_text_from_pdf(full_url)
                        
                        circulars.append({
                            'title': title,
                            'date': date_str,
                            'url': full_url,
                            'source': 'SEBI',
                            'content': content
                        })
                        print(f"Found additional SEBI document: {title[:50]}...")
                        
                except Exception as e:
                    print(f"Error processing SEBI homepage link: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error scraping SEBI homepage: {e}")
        
        return circulars
    
    def scrape_rbi_circulars(self):
        """Scrape RBI circulars using incremental ID pattern and notifications section"""
        circulars = []
        
        # Method 1: Try incremental notification IDs
        try:
            latest_id = self.find_latest_rbi_id()
            
            # Check last 50 notifications from the latest ID to get 40+ circulars
            for notification_id in range(latest_id, latest_id - 50, -1):
                try:
                    url = f"https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id={notification_id}&Mode=0"
                    response = requests.get(url, headers=self.headers, timeout=15)
                    
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        
                        # Extract title
                        title_elem = soup.find('title')
                        title = f"RBI Notification ID {notification_id}"
                        if title_elem:
                            page_title = title_elem.get_text().strip()
                            if 'notification' not in page_title.lower():
                                title = page_title
                        
                        # Try to find a better title in the content
                        if not title or title == f"RBI Notification ID {notification_id}":
                            for elem in soup.find_all(['td', 'div', 'p']):
                                text = elem.get_text(strip=True)
                                if (len(text) > 30 and len(text) < 200 and 
                                    any(keyword in text.lower() for keyword in 
                                        ['circular', 'notification', 'guideline', 'master direction', 'advisory'])):
                                    title = text
                                    break
                        
                        # Extract content
                        content = ""
                        content_div = soup.find('div', {'id': 'content'}) or soup.find('div', class_='content')
                        if content_div:
                            content = content_div.get_text(strip=True)
                        else:
                            # Fallback: get all text content
                            content = soup.get_text(strip=True)
                        
                        # Extract date (try multiple approaches)
                        date_str = datetime.now().strftime('%Y-%m-%d')
                        date_patterns = [
                            r'(\d{1,2}[/-]\d{1,2}[/-]\d{4})',
                            r'(\d{4}[/-]\d{1,2}[/-]\d{1,2})',
                            r'(\w+ \d{1,2}, \d{4})'
                        ]
                        
                        for pattern in date_patterns:
                            date_match = re.search(pattern, content)
                            if date_match:
                                date_str = date_match.group(1)
                                break
                        
                        if len(content) > 100:  # Only add if we have substantial content
                            circulars.append({
                                'title': title,
                                'date': date_str,
                                'url': url,
                                'source': 'RBI',
                                'content': content
                            })
                            print(f"Found RBI notification {notification_id}: {title[:50]}...")
                        
                except Exception as e:
                    print(f"Error processing RBI notification {notification_id}: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error in RBI incremental scraping: {e}")
        
        # Method 2: Scrape RBI press releases page
        try:
            press_url = "https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx"
            print(f"Scraping RBI press releases: {press_url}")
            
            response = requests.get(press_url, headers=self.headers, timeout=30)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for all notification links
            links = soup.find_all('a', href=True)
            for link in links[:30]:  # Increased to get more circulars
                try:
                    href = link.get('href')
                    title = link.get_text(strip=True)
                    
                    # Filter for regulatory documents
                    if (href and title and len(title) > 10 and 
                        any(keyword in title.lower() for keyword in 
                            ['circular', 'notification', 'guideline', 'framework', 'master direction', 
                             'advisory', 'direction', 'instruction', 'policy'])):
                        
                        full_url = urljoin("https://www.rbi.org.in/", href) if not href.startswith('http') else href
                        
                        # Skip if already found
                        if any(c['url'] == full_url for c in circulars):
                            continue
                        
                        # Extract date
                        date_str = datetime.now().strftime('%Y-%m-%d')
                        date_match = re.search(r'(\d{1,2}[-/]\d{1,2}[-/]\d{4})', href + title)
                        if date_match:
                            date_str = date_match.group(1)
                        
                        # Try to extract content
                        content = ""
                        if href.endswith('.pdf'):
                            content = self.extract_text_from_pdf(full_url)
                        
                        circulars.append({
                            'title': title,
                            'date': date_str,
                            'url': full_url,
                            'source': 'RBI',
                            'content': content
                        })
                        print(f"Found RBI press release: {title[:50]}...")
                        
                except Exception as e:
                    print(f"Error processing RBI press release link: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error scraping RBI press releases: {e}")
        
        # Method 3: Try RBI master directions page
        try:
            master_url = "https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx"
            print(f"Scraping RBI master directions: {master_url}")
            
            response = requests.get(master_url, headers=self.headers, timeout=30)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            links = soup.find_all('a', href=True)
            for link in links[:25]:  # Increased to get more master directions
                try:
                    href = link.get('href')
                    title = link.get_text(strip=True)
                    
                    if (href and title and len(title) > 10 and 
                        any(keyword in title.lower() for keyword in 
                            ['circular', 'notification', 'guideline', 'framework', 'master direction', 
                             'advisory', 'direction', 'instruction', 'policy'])):
                        
                        full_url = urljoin("https://www.rbi.org.in/", href) if not href.startswith('http') else href
                        
                        # Skip if already found
                        if any(c['url'] == full_url for c in circulars):
                            continue
                        
                        date_str = datetime.now().strftime('%Y-%m-%d')
                        
                        # Try to extract content
                        content = ""
                        if href.endswith('.pdf'):
                            content = self.extract_text_from_pdf(full_url)
                        
                        circulars.append({
                            'title': title,
                            'date': date_str,
                            'url': full_url,
                            'source': 'RBI',
                            'content': content
                        })
                        print(f"Found RBI master direction: {title[:50]}...")
                        
                except Exception as e:
                    print(f"Error processing RBI master direction: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error scraping RBI master directions: {e}")
        
        return circulars
    
    def extract_pdf_text_with_ocr(self, pdf_url):
        """Extract text from PDF using OCR when regular extraction fails"""
        try:
            # Check if tesseract is available
            try:
                import shutil
                if not shutil.which('tesseract'):
                    print("[WARN] Tesseract OCR not installed. Skipping OCR extraction.")
                    return "OCR extraction skipped: Tesseract not installed"
            except Exception:
                print("[WARN] Could not check for tesseract installation. Attempting OCR anyway.")
            
            print(f"[INFO] Downloading PDF for OCR: {pdf_url}")
            pdf_response = requests.get(pdf_url, headers=self.headers, timeout=self.timeout)
            
            if pdf_response.status_code != 200:
                print(f"[ERROR] Failed to download PDF. Status code: {pdf_response.status_code}")
                return f"Failed to download PDF: {pdf_response.status_code}"
                
            # Convert PDF to images
            images = convert_from_bytes(pdf_response.content)
            text = ""
            
            # Process only first 2 pages for efficiency
            for page_num, image in enumerate(images[:2]):
                try:
                    page_text = pytesseract.image_to_string(image)
                    print(f"[INFO] OCR extracted {len(page_text)} characters from page {page_num+1}")
                    text += page_text + " "
                except Exception as e:
                    print(f"[ERROR] OCR failed for page {page_num+1}: {e}")
                    text += f"[OCR extraction failed for page {page_num+1}] "
                
            return text.strip()
        except Exception as e:
            print(f"[ERROR] Exception while extracting PDF via OCR: {e}")
            return f"Failed to extract via OCR: {e}"
    
    def scrape_npci_circulars(self):
        """Scrape NPCI UPI circulars"""
        circulars = []
        
        try:
            print("[INFO] Fetching NPCI UPI circulars page...")
            url = "https://www.npci.org.in/what-we-do/upi/circular"
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            
            if response.status_code != 200:
                print(f"[ERROR] Failed to access NPCI website. Status code: {response.status_code}")
                return circulars
                
            soup = BeautifulSoup(response.content, "html.parser")
            items = soup.find_all('div', class_='pdf-item')
            print(f"[INFO] Found {len(items)} NPCI circular listing items.")
            
            # Process only the first 10 items for efficiency
            for i, item in enumerate(items[:10]):
                try:
                    # Extract title from <p>
                    title_elem = item.find('p')
                    title = title_elem.get_text(strip=True) if title_elem else "No Title"
                    
                    # Extract PDF link
                    pdf_url = None
                    for a in item.find_all('a', href=True):
                        if a['href'].endswith('.pdf'):
                            pdf_url = a['href']
                            if pdf_url.startswith('/'):
                                pdf_url = "https://www.npci.org.in" + pdf_url
                            break
                    
                    if not pdf_url:
                        print(f"[WARN] No PDF URL found for circular: {title}")
                        continue
                        
                    print(f"[INFO] Processing NPCI Circular {i+1}: {title}")
                    
                    # Try regular PDF extraction first
                    content = self.extract_text_from_pdf(pdf_url)
                    
                    # If regular extraction fails or returns very little text, try OCR
                    if len(content) < 100:
                        print(f"[INFO] Regular PDF extraction yielded insufficient text. Trying OCR...")
                        ocr_content = self.extract_pdf_text_with_ocr(pdf_url)
                        # Only use OCR content if it's better than what we already have
                        if len(ocr_content) > len(content) and not ocr_content.startswith("Failed to extract") and not ocr_content.startswith("OCR extraction skipped"):
                            content = ocr_content
                    
                    # Extract date if possible
                    date_str = datetime.now().strftime('%Y-%m-%d')
                    date_match = re.search(r'(\d{1,2}[-/]\d{1,2}[-/]\d{4}|\d{4}[-/]\d{1,2}[-/]\d{1,2})', title)
                    if date_match:
                        date_str = date_match.group(1)
                    
                    # Generate summary, actions, and risk assessment using AI
                    print(f"[INFO] Generating summary and risk assessment for NPCI circular: {title[:50]}...")
                    summary, actions, monetary_impact, complexity, urgency, business_impact = self.ai_service.generate_summary_and_actions(content, title)
                    
                    # Use AI-provided risk assessment if available, otherwise use our assessment
                    if monetary_impact and complexity and urgency:
                        # Convert AI risk assessment to our risk level format
                        if monetary_impact == "High" or complexity == "High" or urgency == "High":
                            risk_level = "high"
                            severity = "High"
                        elif monetary_impact == "Medium" or complexity == "Medium" or urgency == "Medium":
                            risk_level = "medium"
                            severity = "Medium"
                        else:
                            risk_level = "low"
                            severity = "Low"
                    else:
                        # Fallback to our assessment
                        risk_level = self._assess_risk_level(content, actions)
                        severity = self._assess_severity(content, actions)
                    
                    circulars.append({
                        'title': title,
                        'date': date_str,
                        'url': pdf_url,
                        'source': 'NPCI',
                        'content': content,
                        'summary': summary,
                        'actions': actions,
                        'risk_level': risk_level,
                        'severity': severity
                    })
                    print(f"[INFO] Added NPCI circular with summary and risk assessment: {title[:50]}...")
                    
                except Exception as e:
                    print(f"[ERROR] Error processing NPCI circular item: {e}")
                    continue
                    
        except Exception as e:
            print(f"[ERROR] Error scraping NPCI circulars: {e}")
            
        return circulars
    
    def _assess_risk_level(self, content, actions):
        """Assess risk level based on content and actions"""
        # Keywords indicating high risk
        high_risk_keywords = [
            'immediate compliance', 'mandatory', 'penalty', 'violation', 'fine', 
            'critical', 'urgent', 'deadline', 'non-compliance', 'legal action',
            'significant impact', 'material change', 'substantial', 'major'
        ]
        
        # Keywords indicating medium risk
        medium_risk_keywords = [
            'recommended', 'should', 'advised', 'important', 'consider', 
            'update', 'modify', 'change', 'review', 'assess'
        ]
        
        # Count keyword occurrences
        text = (content + ' ' + actions).lower()
        high_count = sum(1 for keyword in high_risk_keywords if keyword.lower() in text)
        medium_count = sum(1 for keyword in medium_risk_keywords if keyword.lower() in text)
        
        # Determine risk level
        if high_count >= 3:
            return 'High'
        elif high_count >= 1 or medium_count >= 4:
            return 'Medium'
        else:
            return 'Low'
    
    def _assess_severity(self, content, actions):
        """Assess severity based on content and actions"""
        # Keywords indicating high severity
        high_severity_keywords = [
            'immediately', 'urgent', 'critical', 'severe', 'serious', 
            'significant', 'major', 'essential', 'required', 'must'
        ]
        
        # Count keyword occurrences
        text = (content + ' ' + actions).lower()
        severity_count = sum(1 for keyword in high_severity_keywords if keyword.lower() in text)
        
        # Determine severity
        if severity_count >= 3 or 'immediately' in text or 'urgent' in text:
            return 'High'
        elif severity_count >= 1:
            return 'Medium'
        else:
            return 'Low'
    
    def scrape_all_sources(self):
        """Scrape all regulatory sources"""
        print("Starting comprehensive regulatory scraping...")
        
        all_circulars = []
        
        # Scrape RBI
        print("\n=== Scraping RBI ===")
        rbi_circulars = self.scrape_rbi_circulars()
        all_circulars.extend(rbi_circulars)
        print(f"Found {len(rbi_circulars)} RBI circulars")
        
        # Scrape SEBI
        print("\n=== Scraping SEBI ===")
        sebi_circulars = self.scrape_sebi_circulars()
        all_circulars.extend(sebi_circulars)
        print(f"Found {len(sebi_circulars)} SEBI circulars")
        
        # Scrape NPCI
        print("\n=== Scraping NPCI ===")
        npci_circulars = self.scrape_npci_circulars()
        all_circulars.extend(npci_circulars)
        print(f"Found {len(npci_circulars)} NPCI circulars")
        
        print(f"\nTotal circulars found: {len(all_circulars)}")
        return all_circulars
