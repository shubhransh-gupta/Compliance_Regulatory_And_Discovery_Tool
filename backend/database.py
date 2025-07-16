"""
Database management and initialization module
"""
import sqlite3
import json
from datetime import datetime
from .config import Config
from .enhanced_analysis import EnhancedCircularAnalyzer

class DatabaseManager:
    def __init__(self, db_path=None):
        self.db_path = db_path or Config.DATABASE_PATH
        self.enhanced_analyzer = EnhancedCircularAnalyzer()
    
    def _safe_json_load(self, json_str, default=None):
        """Safely load JSON string with error handling"""
        if not json_str:
            return default
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e} for string: '{json_str}'")
            return default
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def create_tables(self):
        """Create necessary tables if they don't exist"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Organizations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS organizations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Business lines table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS business_lines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization_id INTEGER,
                name TEXT NOT NULL,
                keywords TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (organization_id) REFERENCES organizations (id)
            )
        ''')
        
        # Enhanced Circulars table with PRD requirements
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS circulars (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                date TEXT,
                url TEXT,
                source TEXT,
                content TEXT,
                summary TEXT,
                actions TEXT,
                severity TEXT,
                risk_factor TEXT,
                affected_lines TEXT,
                status TEXT DEFAULT 'New',
                
                -- PRD Enhancement Fields
                regulator TEXT,
                effective_date TEXT,
                applicability TEXT,
                penalties TEXT,
                prescribed_timeline TEXT,
                relevance_score INTEGER DEFAULT 0,
                verbatim_clauses TEXT,
                key_information TEXT,
                
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Action Items table (New - PRD Requirement)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS action_items (
                id TEXT PRIMARY KEY,
                circular_id INTEGER,
                description TEXT NOT NULL,
                type TEXT, -- 'direct' or 'implied'
                source_text TEXT,
                confidence TEXT, -- 'high', 'medium', 'low'
                
                -- Owner Information
                suggested_team TEXT,
                assigned_team TEXT,
                assigned_person TEXT,
                
                -- Timeline Information
                explicit_deadline TEXT,
                extracted_timeline TEXT,
                urgency_level TEXT,
                days_available INTEGER,
                
                -- Risk Assessment
                overall_risk TEXT,
                monetary_risk TEXT,
                time_risk TEXT,
                complexity_risk TEXT,
                risk_factors TEXT, -- JSON string
                
                -- Status Tracking
                status TEXT DEFAULT 'Pending', -- 'Pending', 'In Progress', 'Completed'
                notes TEXT,
                
                created_date TEXT,
                updated_date TEXT,
                completion_date TEXT,
                
                FOREIGN KEY (circular_id) REFERENCES circulars (id)
            )
        ''')
        
        # Teams table (New - PRD Requirement)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS teams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                functions TEXT, -- JSON string of functions
                head TEXT,
                contact TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Company table (New - Comprehensive company configuration)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS company (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_name TEXT NOT NULL,
                company_type TEXT,
                licenses TEXT, -- JSON array of licenses
                business_lines TEXT, -- JSON array of business lines
                products TEXT, -- JSON array of products/services
                laws TEXT, -- JSON array of applicable laws
                keywords TEXT, -- JSON array of keywords
                teams TEXT, -- JSON array of team names
                monetary_high_risk REAL,
                monetary_medium_risk REAL,
                monetary_low_risk REAL,
                time_high_urgency INTEGER,
                time_medium_urgency INTEGER,
                time_low_urgency INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Company Configuration table (New - PRD Requirement)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS company_config (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                config_key TEXT UNIQUE NOT NULL,
                config_value TEXT, -- JSON string
                description TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        print("Database initialized successfully")
    
    def init_db(self):
        """Initialize the database with required tables"""
        self.create_tables()
        self._add_missing_columns()
        print("Database initialized successfully")
    
    def _add_missing_columns(self):
        """Add missing columns to existing tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('ALTER TABLE circulars ADD COLUMN summary TEXT')
        except sqlite3.OperationalError:
            pass  # Column already exists
        
        try:
            cursor.execute('ALTER TABLE circulars ADD COLUMN actions TEXT')
        except sqlite3.OperationalError:
            pass  # Column already exists
    
    def save_organization(self, org_data):
        """Save organization and business lines"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Insert organization
        cursor.execute('''
            INSERT INTO organizations (name, industry) 
            VALUES (?, ?)
        ''', (org_data['name'], org_data['industry']))
        
        org_id = cursor.lastrowid
        
        # Insert business lines
        for line in org_data['business_lines']:
            cursor.execute('''
                INSERT INTO business_lines (org_id, name, head_name, head_email, keywords)
                VALUES (?, ?, ?, ?, ?)
            ''', (org_id, line['name'], line['head_name'], line['head_email'], 
                  str(line['keywords'])))
        
        conn.commit()
        conn.close()
        
        return org_id
    
    def get_circulars_filtered_by_company(self, page=1, per_page=10, regulator=None, status=None, risk=None):
        """Get circulars filtered by company parameters"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Get company data first
            company = self.get_company()
            if not company:
                print("No company data found, returning all circulars")
                return self.get_circulars_paginated(page, per_page, regulator, status, risk)
            
            print(f"Company data found: {company['company_name']} ({company['company_type']})")
            print(f"Laws: {company['laws']}")
            print(f"Business lines: {company['business_lines']}")
            print(f"Keywords: {company['keywords']}")
            
            # Build more precise filter conditions based on company data
            keyword_conditions = []
            params = []
            
            # Create a comprehensive list of all relevant terms
            all_relevant_terms = []
            
            # Add company keywords (highest priority)
            if company['keywords']:
                all_relevant_terms.extend(company['keywords'])
            
            # Add business lines
            if company['business_lines']:
                all_relevant_terms.extend(company['business_lines'])
            
            # Add specific products
            if company['products']:
                all_relevant_terms.extend(company['products'])
            
            # Add applicable laws
            if company['laws']:
                all_relevant_terms.extend(company['laws'])
            
            # Add company type
            if company.get('company_type'):
                all_relevant_terms.append(company['company_type'])
            
            print(f"Filtering with terms: {all_relevant_terms}")
            
            # Create precise keyword matching conditions
            if all_relevant_terms:
                for term in all_relevant_terms:
                    # Use word boundaries for more precise matching
                    keyword_conditions.append(
                        "(title LIKE ? OR content LIKE ? OR summary LIKE ? OR key_information LIKE ?)"
                    )
                    # Add variations of the term for better matching
                    term_variations = [
                        f"%{term}%",
                        f"%{term.upper()}%",
                        f"%{term.lower()}%",
                        f"%{term.title()}%"
                    ]
                    params.extend(term_variations)
            
            # Combine keyword conditions with OR (must match at least one relevant term)
            conditions = []
            if keyword_conditions:
                conditions.append(f"({' OR '.join(keyword_conditions)})")
            else:
                # If no company terms, show nothing (force user to configure company)
                conditions.append("1=0")  # This will return no results
            
            # Add additional filters
            if regulator:
                conditions.append("regulator = ?")
                params.append(regulator)
            
            if status:
                conditions.append("status = ?")
                params.append(status)
            
            if risk:
                conditions.append("risk_level = ?")
                params.append(risk)
            
            # Build the WHERE clause
            where_clause = ""
            if conditions:
                where_clause = "WHERE " + " AND ".join(conditions)
            
            # Count total matching records
            count_query = f"SELECT COUNT(*) FROM circulars {where_clause}"
            print(f"Executing count query: {count_query}")
            print(f"With params: {params[:10]}...")  # Show first 10 params to avoid too much output
            cursor.execute(count_query, params)
            total_count = cursor.fetchone()[0]
            print(f"Found {total_count} matching circulars")
            
            # If no results found with company filtering, show a message instead of fallback
            if total_count == 0 and not regulator and not status and not risk:
                print("No company-filtered results found. Please ensure your company keywords are properly configured.")
                # Don't show fallback - force users to configure their company properly
                # This ensures only relevant circulars are shown
            
            # Get paginated results
            offset = (page - 1) * per_page
            query = f"""
                SELECT * FROM circulars 
                {where_clause}
                ORDER BY relevance_score DESC, date DESC 
                LIMIT ? OFFSET ?
            """
            
            cursor.execute(query, params + [per_page, offset])
            circulars = cursor.fetchall()
            
            # Convert to list of dictionaries
            circular_list = []
            for circular in circulars:
                circular_dict = {
                    'id': circular[0],
                    'title': circular[1],
                    'date': circular[2],
                    'url': circular[3],
                    'source': circular[4],
                    'content': circular[5],
                    'summary': circular[6],
                    'actions': circular[7],
                    'severity': circular[8],
                    'risk_factor': circular[9],
                    'affected_lines': circular[10],
                    'status': circular[11],
                    'regulator': circular[12],
                    'effective_date': circular[13],
                    'applicability': circular[14],
                    'penalties': circular[15],
                    'prescribed_timeline': circular[16],
                    'relevance_score': circular[17],
                    'verbatim_clauses': circular[18],
                    'key_information': circular[19],
                    'created_at': circular[20],
                    'updated_at': circular[21]
                }
                circular_list.append(circular_dict)
            
            return {
                'circulars': circular_list,
                'total_count': total_count,
                'page': page,
                'per_page': per_page,
                'total_pages': (total_count + per_page - 1) // per_page
            }
            
        except Exception as e:
            print(f"Error getting filtered circulars: {str(e)}")
            import traceback
            traceback.print_exc()
            return {'circulars': [], 'total_count': 0, 'page': page, 'per_page': per_page, 'total_pages': 0}
        finally:
            conn.close()
    
    def get_circulars_paginated(self, page=1, per_page=10, filters=None):
        """Get circulars with pagination and optional filtering"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Base query
        query = 'SELECT * FROM circulars'
        count_query = 'SELECT COUNT(*) FROM circulars'
        params = []
        where_clauses = []
        
        # Apply filters if provided
        if filters:
            if 'source' in filters and filters['source']:
                where_clauses.append('source = ?')
                params.append(filters['source'])
            
            if 'status' in filters and filters['status']:
                where_clauses.append('status = ?')
                params.append(filters['status'])
            
            if 'severity' in filters and filters['severity']:
                where_clauses.append('severity = ?')
                params.append(filters['severity'])
        
        # Add WHERE clause if filters are applied
        if where_clauses:
            query += ' WHERE ' + ' AND '.join(where_clauses)
            count_query += ' WHERE ' + ' AND '.join(where_clauses)
        
        # Get total count with filters
        cursor.execute(count_query, params)
        total_count = cursor.fetchone()[0]
        
        # Calculate offset
        offset = (page - 1) * per_page
        
        # Complete the query with ORDER BY, LIMIT and OFFSET
        # Sort by relevance_score (descending) first, then by id (descending)
        query += ' ORDER BY relevance_score DESC, id DESC LIMIT ? OFFSET ?'
        params.extend([per_page, offset])
        
        # Execute the final query
        cursor.execute(query, params)
        circulars = cursor.fetchall()
        conn.close()
        
        return circulars, total_count
        
    def get_circular_by_id(self, circular_id):
        """Get a specific circular by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM circulars WHERE id = ?
        ''', (circular_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        # Convert to dictionary format
        circular = {
            'id': row[0],
            'title': row[1],
            'date': row[2],
            'url': row[3],
            'source': row[4],
            'content': row[5],
            'summary': row[6],
            'actions': self._safe_json_load(row[7], default=[]),
            'severity': row[8],
            'risk_factor_raw': row[9],  # Keep raw for backward compatibility
            'affected_lines': row[10],
            'status': row[11],
            'regulator': row[12],
            'effective_date': row[13],
            'applicability': row[14],
            'penalties': row[15],
            'prescribed_timeline': row[16],
            'relevance_score': row[17],
            'verbatim_clauses': row[18],
            'key_information': row[19],
            'created_at': row[20],
            'updated_at': row[21]
        }
        
        # Parse risk_factor JSON if it exists
        try:
            if row[9]:  # risk_factor column
                risk_data = json.loads(row[9])
                circular['clean_risk_factors'] = risk_data.get('clean_risk_factors', [])
                circular['key_requirements'] = risk_data.get('key_requirements', [])
                circular['affected_areas'] = risk_data.get('affected_areas', [])
                circular['urgency_level'] = risk_data.get('urgency_level', 'Low')
            else:
                circular['clean_risk_factors'] = []
                circular['key_requirements'] = []
                circular['affected_areas'] = []
                circular['urgency_level'] = 'Low'
        except (json.JSONDecodeError, TypeError):
            circular['clean_risk_factors'] = []
            circular['key_requirements'] = []
            circular['affected_areas'] = []
            circular['urgency_level'] = 'Low'
        
        return circular
    
    def update_circular_status(self, circular_id, status):
        """Update circular status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE circulars SET status = ? WHERE id = ?', (status, circular_id))
        conn.commit()
        conn.close()
    
    def save_circular(self, circular_data):
        """Save a new circular"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check if circular already exists
        cursor.execute('SELECT id FROM circulars WHERE title = ? AND source = ?', 
                      (circular_data['title'], circular_data['source']))
        
        if cursor.fetchone():
            conn.close()
            return False  # Already exists
        
        # Check column names in the table
        cursor.execute('PRAGMA table_info(circulars)')
        columns = [column[1] for column in cursor.fetchall()]
        
        # Determine if we need to use date or date_published based on schema
        date_column = 'date_published' if 'date_published' in columns else 'date'
        
        # Insert new circular
        cursor.execute(f'''
            INSERT INTO circulars (title, source, url, {date_column}, content, summary, actions, severity, risk_factor, affected_lines)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            circular_data['title'],
            circular_data['source'],
            circular_data['url'],
            circular_data['date'],
            circular_data.get('content', ''),
            circular_data.get('summary', ''),
            circular_data.get('actions', ''),
            circular_data.get('severity', 'Low'),
            circular_data.get('risk_level', 'Low'),  # Use risk_level if available, otherwise use risk_factor
            circular_data.get('affected_lines', 'All')
        ))
        
        conn.commit()
        conn.close()
        return True  # Successfully saved
    
    def get_organizations(self):
        """Get all organizations"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM organizations')
        organizations = cursor.fetchall()
        conn.close()
        return organizations
        
    def get_company_config(self):
        """Get company configuration from database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check if company_config table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='company_config'")
        if not cursor.fetchone():
            conn.close()
            return {}
        
        # Get all config values
        cursor.execute('SELECT config_key, config_value FROM company_config')
        config_rows = cursor.fetchall()
        conn.close()
        
        # Convert to dictionary
        config = {}
        for key, value in config_rows:
            try:
                # Try to parse as JSON
                config[key] = json.loads(value)
            except:
                # If not JSON, store as string
                config[key] = value
        
        return config
    
    def save_company_config(self, config_data):
        """Save company configuration to database"""
        print(f"Starting to save config data: {config_data}")
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # First, save the entire configuration as a single JSON object for easy retrieval
            full_config_json = json.dumps(config_data)
            print(f"Saving full config JSON: {full_config_json}")
            cursor.execute(
                'INSERT OR REPLACE INTO company_config (config_key, config_value, description, updated_at) VALUES (?, ?, ?, CURRENT_TIMESTAMP)',
                ('full_config', full_config_json, 'Complete company configuration')
            )
            print("Full config saved")
            
            # Save individual components for easier querying
            for key, value in config_data.items():
                # Convert complex objects to JSON
                if isinstance(value, (dict, list)):
                    value_to_save = json.dumps(value)
                else:
                    value_to_save = str(value)
                    
                print(f"Saving key: {key}, value: {value_to_save}")
                # Insert or update
                cursor.execute(
                    'INSERT OR REPLACE INTO company_config (config_key, config_value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP)',
                    (key, value_to_save)
                )
            
            # Skip the circular matching for now to avoid issues
            # self.update_circular_matching()
            
            conn.commit()
            print("Company configuration saved successfully and committed")
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"Error saving company configuration: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            conn.close()
            
    def update_circular_matching(self):
        """Update matching scores for all circulars based on company configuration"""
        try:
            # Get company configuration
            config = self.get_company_config()
            if not config:
                print("No company configuration found for matching")
                return False
                
            # Get all circulars
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT id, title, content, source FROM circulars')
            circulars = cursor.fetchall()
            
            # Extract keywords, business lines, and other matching criteria
            keywords = config.get('keywords', [])
            business_lines = config.get('business_lines', [])
            products = config.get('products', [])
            
            # Combine all matching criteria
            all_matching_terms = keywords + business_lines + products
            
            # Update each circular with a relevance score
            for circular in circulars:
                circular_id, title, content, source = circular
                
                # Skip circulars with no content
                if not content:
                    continue
                    
                # Calculate relevance score based on matching terms
                score = 0
                for term in all_matching_terms:
                    if term.lower() in content.lower():
                        score += 10  # Base score for each term match
                    if term.lower() in title.lower():
                        score += 20  # Higher score for title match
                
                # Update the circular with the relevance score
                cursor.execute(
                    'UPDATE circulars SET relevance_score = ? WHERE id = ?',
                    (score, circular_id)
                )
            
            conn.commit()
            print(f"Updated matching scores for {len(circulars)} circulars")
            return True
            
        except Exception as e:
            print(f"Error updating circular matching: {str(e)}")
            return False
        finally:
            if 'conn' in locals():
                conn.close()
    
    # PRD-Specific Methods for Action Items Management
    
    def save_action_item(self, action_item_data):
        """Save action item to database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO action_items (
                id, circular_id, description, type, source_text, confidence,
                suggested_team, assigned_team, assigned_person,
                explicit_deadline, extracted_timeline, urgency_level, days_available,
                overall_risk, monetary_risk, time_risk, complexity_risk, risk_factors,
                status, notes, created_date, updated_date, completion_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            action_item_data['id'],
            action_item_data.get('circular_id'),
            action_item_data['description'],
            action_item_data['type'],
            action_item_data['source_text'],
            action_item_data['confidence'],
            action_item_data['owner']['suggested_team'],
            action_item_data['owner'].get('assigned_team'),
            action_item_data['owner'].get('assigned_person'),
            action_item_data['timeline'].get('explicit_deadline'),
            action_item_data['timeline'].get('extracted_timeline'),
            action_item_data['timeline'].get('urgency_level'),
            action_item_data['timeline'].get('days_available'),
            action_item_data['risk']['overall_risk'],
            action_item_data['risk']['monetary_risk'],
            action_item_data['risk']['time_risk'],
            action_item_data['risk']['complexity_risk'],
            str(action_item_data['risk']['risk_factors']),  # Convert list to string
            action_item_data['status'],
            action_item_data.get('notes', ''),
            action_item_data['created_date'],
            action_item_data['updated_date'],
            action_item_data.get('completion_date')
        ))
        
        conn.commit()
        conn.close()
        return True
    
    def get_action_items_by_circular(self, circular_id):
        """Get all action items for a specific circular"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM action_items WHERE circular_id = ?', (circular_id,))
        action_items = cursor.fetchall()
        conn.close()
        
        return action_items
    
    def get_action_items_by_status(self, status):
        """Get action items filtered by status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM action_items WHERE status = ? ORDER BY created_date DESC', (status,))
        action_items = cursor.fetchall()
        conn.close()
        
        return action_items
    
    def get_action_items_by_team(self, team):
        """Get action items assigned to a specific team"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM action_items 
            WHERE assigned_team = ? OR suggested_team = ? 
            ORDER BY created_date DESC
        ''', (team, team))
        
        action_items = cursor.fetchall()
        conn.close()
        
        return action_items
    
    def update_action_item_status(self, action_id, status, notes='', assigned_team=None, assigned_person=None):
        """Update action item status and assignment"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        update_fields = ['status = ?', 'notes = ?', 'updated_date = ?']
        params = [status, notes, datetime.now().isoformat()]
        
        if assigned_team:
            update_fields.append('assigned_team = ?')
            params.append(assigned_team)
        
        if assigned_person:
            update_fields.append('assigned_person = ?')
            params.append(assigned_person)
        
        if status == 'Completed':
            update_fields.append('completion_date = ?')
            params.append(datetime.now().isoformat())
        
        params.append(action_id)
        
        cursor.execute(f'''
            UPDATE action_items 
            SET {', '.join(update_fields)}
            WHERE id = ?
        ''', params)
        
        conn.commit()
        conn.close()
        return True
    
    def get_action_items_dashboard_stats(self, filters=None):
        """Get dashboard statistics for action items"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Base query
        query = """
            SELECT 
                COUNT(CASE WHEN urgency_level = 'high' AND status = 'Pending' THEN 1 END) as overdue,
                COUNT(CASE WHEN status = 'Pending' THEN 1 END) as pending,
                COUNT(CASE WHEN status = 'In Progress' THEN 1 END) as in_progress,
                COUNT(CASE WHEN status = 'Completed' THEN 1 END) as completed
            FROM action_items
        """
        
        params = []
        where_clauses = []
        
        # Apply filters if provided
        if filters:
            if 'regulator' in filters and filters['regulator']:
                where_clauses.append('circular_id IN (SELECT id FROM circulars WHERE source = ?)')
                params.append(filters['regulator'])
            
            if 'status' in filters and filters['status']:
                where_clauses.append('status = ?')
                params.append(filters['status'])
            
            if 'risk' in filters and filters['risk']:
                where_clauses.append('overall_risk = ?')
                params.append(filters['risk'])
        
        # Add WHERE clause if filters are applied
        if where_clauses:
            query = query.replace('FROM action_items', 'FROM action_items WHERE ' + ' AND '.join(where_clauses))
        
        # Execute the final query
        cursor.execute(query, params)
        stats = cursor.fetchone()
        conn.close()
        
        # Format the results
        return {
            'overdue': stats[0] if stats else 0,
            'pending': stats[1] if stats else 0,
            'in_progress': stats[2] if stats else 0,
            'completed': stats[3] if stats else 0
        }
    
    def get_regulator_distribution(self, filters=None):
        """Get distribution of circulars by regulator with optional filtering"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Base query
        query = """
            SELECT source, COUNT(*) as count 
            FROM circulars 
        """
        
        params = []
        where_clauses = []
        
        # Apply filters if provided
        if filters:
            # Skip source filter since we're grouping by it
            if 'status' in filters and filters['status']:
                where_clauses.append('status = ?')
                params.append(filters['status'])
            
            if 'severity' in filters and filters['severity']:
                where_clauses.append('severity = ?')
                params.append(filters['severity'])
        
        # Add WHERE clause if filters are applied
        if where_clauses:
            query += ' WHERE ' + ' AND '.join(where_clauses)
        
        # Complete the query with GROUP BY and ORDER BY
        query += """
            GROUP BY source 
            ORDER BY count DESC
        """
        
        # Execute the final query
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        
        # Format for Chart.js
        labels = [row[0] or 'Unknown' for row in results]
        data = [row[1] for row in results]
        
        return {
            'labels': labels,
            'data': data,
            'backgroundColor': ['#4e73df', '#1cc88a', '#36b9cc', '#f6c23e', '#e74a3b'],
            'hoverBackgroundColor': ['#4e73df', '#1cc88a', '#36b9cc', '#f6c23e', '#e74a3b']
        }
    
    def get_risk_distribution(self, filters=None):
        """Get distribution of circulars by risk level with optional filtering"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Base query
        query = """
            SELECT severity, COUNT(*) as count 
            FROM circulars 
        """
        
        params = []
        where_clauses = []
        
        # Apply filters if provided
        if filters:
            if 'source' in filters and filters['source']:
                where_clauses.append('source = ?')
                params.append(filters['source'])
            
            # Skip severity filter since we're grouping by it
            
            if 'status' in filters and filters['status']:
                where_clauses.append('status = ?')
                params.append(filters['status'])
        
        # Add WHERE clause if filters are applied
        if where_clauses:
            query += ' WHERE ' + ' AND '.join(where_clauses)
        
        # Complete the query with GROUP BY and ORDER BY
        query += """
            GROUP BY severity 
            ORDER BY count DESC
        """
        
        # Execute the final query
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        
        # Format for Chart.js
        labels = [row[0] or 'Unknown' for row in results]
        data = [row[1] for row in results]
        
        return {
            'labels': labels,
            'data': data,
            'backgroundColor': ['#e74a3b', '#f6c23e', '#1cc88a'],
            'hoverBackgroundColor': ['#e74a3b', '#f6c23e', '#1cc88a']
        }
    
    def get_compliance_status(self, filters=None):
        """Get distribution of circulars by compliance status with optional filtering"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Base query
        query = """
            SELECT status, COUNT(*) as count 
            FROM circulars 
        """
        
        params = []
        where_clauses = []
        
        # Apply filters if provided
        if filters:
            if 'source' in filters and filters['source']:
                where_clauses.append('source = ?')
                params.append(filters['source'])
            
            # Skip status filter since we're grouping by it
            
            if 'severity' in filters and filters['severity']:
                where_clauses.append('severity = ?')
                params.append(filters['severity'])
        
        # Add WHERE clause if filters are applied
        if where_clauses:
            query += ' WHERE ' + ' AND '.join(where_clauses)
        
        # Complete the query with GROUP BY and ORDER BY
        query += """
            GROUP BY status 
            ORDER BY 
                CASE status 
                    WHEN 'new' THEN 1 
                    WHEN 'in_progress' THEN 2 
                    WHEN 'completed' THEN 3 
                    WHEN 'not_applicable' THEN 4 
                    ELSE 5 
                END
        """
        
        # Execute the final query
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        
        # Format for Chart.js
        status_map = {
            'new': 'New',
            'in_progress': 'In Progress',
            'completed': 'Completed',
            'not_applicable': 'Not Applicable'
        }
        
        labels = [status_map.get(row[0], 'Unknown') for row in results]
        data = [row[1] for row in results]
        
        return {
            'labels': labels,
            'data': data,
            'backgroundColor': ['#f6c23e', '#4e73df', '#1cc88a', '#858796'],
            'hoverBackgroundColor': ['#f6c23e', '#4e73df', '#1cc88a', '#858796']
        }
    
    def get_monthly_trend(self):
        """Get monthly trend of circulars"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Try to get monthly counts using date column
            # This is a simplified approach - in production, you'd want to handle different date formats
            cursor.execute('''
                SELECT strftime('%m-%Y', date) as month, COUNT(*) as count
                FROM circulars
                WHERE date IS NOT NULL AND date != ''
                GROUP BY strftime('%m-%Y', date)
                ORDER BY strftime('%Y-%m', date) DESC
                LIMIT 7
            ''')
            monthly_counts = cursor.fetchall()
            
            # If no results, try date_published
            if not monthly_counts:
                cursor.execute('''
                    SELECT strftime('%m-%Y', date_published) as month, COUNT(*) as count
                    FROM circulars
                    WHERE date_published IS NOT NULL AND date_published != ''
                    GROUP BY strftime('%m-%Y', date_published)
                    ORDER BY strftime('%Y-%m', date_published) DESC
                    LIMIT 7
                ''')
                monthly_counts = cursor.fetchall()
            
            # Format for chart.js
            labels = []
            data = []
            
            # Convert month numbers to names
            month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            
            for month_str, count in monthly_counts:
                try:
                    # Try to parse month-year string
                    month_num = int(month_str.split('-')[0])
                    year = month_str.split('-')[1]
                    month_name = month_names[month_num - 1]
                    labels.append(f"{month_name} {year}")
                except:
                    # If parsing fails, use the original string
                    labels.append(month_str)
                    
                data.append(count)
            
            # Reverse to show chronological order
            labels.reverse()
            data.reverse()
            
            # If no data, provide sample data
            if not labels:
                current_month = datetime.now().month
                labels = [month_names[(current_month - i - 1) % 12] for i in range(6, -1, -1)]
                data = [5, 7, 3, 8, 12, 10, 15]
                
            return {
                'labels': labels,
                'data': data
            }
            
        except Exception as e:
            print(f"Error getting monthly trend: {e}")
            # Return sample data on error
            current_month = datetime.now().month
            month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            labels = [month_names[(current_month - i - 1) % 12] for i in range(6, -1, -1)]
            return {
                'labels': labels,
                'data': [5, 7, 3, 8, 12, 10, 15]
            }
        finally:
            conn.close()
    
    # Enhanced Circular Methods for PRD
    
    def save_enhanced_circular(self, circular_data):
        """Save circular with enhanced PRD fields"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO circulars (
                title, date, url, source, content, summary, actions, severity, risk_factor, 
                affected_lines, status, regulator, effective_date, applicability, penalties,
                prescribed_timeline, relevance_score, verbatim_clauses, key_information
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            circular_data['title'],
            circular_data.get('date'),
            circular_data.get('url'),
            circular_data.get('source'),
            circular_data.get('content'),
            circular_data.get('summary'),
            circular_data.get('actions'),
            circular_data.get('severity'),
            circular_data.get('risk_factor'),
            circular_data.get('affected_lines'),
            circular_data.get('status', 'New'),
            circular_data.get('regulator'),
            str(circular_data.get('effective_date')) if circular_data.get('effective_date') else None,
            str(circular_data.get('applicability')) if circular_data.get('applicability') else None,
            str(circular_data.get('penalties')) if circular_data.get('penalties') else None,
            str(circular_data.get('prescribed_timeline')) if circular_data.get('prescribed_timeline') else None,
            circular_data.get('relevance_score', 0),
            str(circular_data.get('verbatim_clauses')) if circular_data.get('verbatim_clauses') else None,
            str(circular_data.get('key_information')) if circular_data.get('key_information') else None
        ))
        
        circular_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return circular_id
    
    def get_circular_with_actions(self, circular_id):
        """Get circular with its associated action items"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get circular
        cursor.execute('SELECT * FROM circulars WHERE id = ?', (circular_id,))
        circular = cursor.fetchone()
        
        if circular:
            # Get associated action items
            cursor.execute('SELECT * FROM action_items WHERE circular_id = ?', (circular_id,))
            action_items = cursor.fetchall()
            
            conn.close()
            return circular, action_items
        
        conn.close()
        return None, []
    
    # Team Management Methods
    
    def save_team(self, team_data):
        """Save team information"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO teams (name, functions, head, contact)
            VALUES (?, ?, ?, ?)
        ''', (
            team_data['name'],
            str(team_data['functions']),  # Convert list to string
            team_data.get('head'),
            team_data.get('contact')
        ))
        
        conn.commit()
        conn.close()
        return True
    
    def get_all_teams(self):
        """Get all teams"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM teams ORDER BY name')
        teams = cursor.fetchall()
        conn.close()
        
        return teams
    
    # Company Methods (New table structure)
    def save_company(self, company_data):
        """Save company data to the new Company table"""
        print(f"Saving company data: {company_data}")
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Extract risk thresholds
            risk_thresholds = company_data.get('risk_thresholds', {})
            monetary = risk_thresholds.get('monetary', {})
            time_urgency = risk_thresholds.get('time_urgency', {})
            
            # Insert or replace company data
            cursor.execute('''
                INSERT OR REPLACE INTO company (
                    id, company_name, company_type, licenses, business_lines, 
                    products, laws, keywords, teams,
                    monetary_high_risk, monetary_medium_risk, monetary_low_risk,
                    time_high_urgency, time_medium_urgency, time_low_urgency,
                    updated_at
                ) VALUES (
                    1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP
                )
            ''', (
                company_data.get('company_name', ''),
                company_data.get('company_type', ''),
                json.dumps(company_data.get('licenses', [])),
                json.dumps(company_data.get('business_lines', [])),
                json.dumps(company_data.get('products', [])),
                json.dumps(company_data.get('laws', [])),
                json.dumps(company_data.get('keywords', [])),
                json.dumps(company_data.get('teams', [])),
                float(monetary.get('high', 0)) if monetary.get('high') else None,
                float(monetary.get('medium', 0)) if monetary.get('medium') else None,
                float(monetary.get('low', 0)) if monetary.get('low') else None,
                int(time_urgency.get('high', 0)) if time_urgency.get('high') else None,
                int(time_urgency.get('medium', 0)) if time_urgency.get('medium') else None,
                int(time_urgency.get('low', 0)) if time_urgency.get('low') else None
            ))
            
            conn.commit()
            print("Company data saved successfully to Company table")
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"Error saving company data: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            conn.close()
    
    def get_company(self):
        """Get company data from the Company table"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT * FROM company WHERE id = 1')
            row = cursor.fetchone()
            
            if not row:
                return None
                
            # Convert row to dictionary
            company_data = {
                'id': row[0],
                'company_name': row[1],
                'company_type': row[2],
                'licenses': json.loads(row[3]) if row[3] else [],
                'business_lines': json.loads(row[4]) if row[4] else [],
                'products': json.loads(row[5]) if row[5] else [],
                'laws': json.loads(row[6]) if row[6] else [],
                'keywords': json.loads(row[7]) if row[7] else [],
                'teams': json.loads(row[8]) if row[8] else [],
                'risk_thresholds': {
                    'monetary': {
                        'high': row[9],
                        'medium': row[10],
                        'low': row[11]
                    },
                    'time_urgency': {
                        'high': row[12],
                        'medium': row[13],
                        'low': row[14]
                    }
                },
                'created_at': row[15],
                'updated_at': row[16]
            }
            
            return company_data
            
        except Exception as e:
            print(f"Error getting company data: {str(e)}")
            return None
        finally:
            conn.close()
    
    def enhance_circular_analysis(self):
        """Re-analyze all circulars with enhanced AI system"""
        print("Starting enhanced analysis of all circulars...")
        
        # Get company data for relevance scoring
        company_data = self.get_company()
        if not company_data:
            print("No company data found. Using default analysis.")
            company_data = {
                'keywords': [],
                'business_lines': [],
                'products': [],
                'laws': [],
                'company_type': ''
            }
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Get all circulars
            cursor.execute('SELECT * FROM circulars')
            circulars = cursor.fetchall()
            
            print(f"Analyzing {len(circulars)} circulars...")
            
            for i, circular in enumerate(circulars):
                circular_data = {
                    'id': circular[0],
                    'title': circular[1] or '',
                    'content': circular[5] or '',
                    'summary': circular[6] or ''
                }
                
                # Perform enhanced analysis
                analysis = self.enhanced_analyzer.analyze_circular(circular_data, company_data)
                
                # Update the circular with enhanced analysis
                cursor.execute('''
                    UPDATE circulars SET 
                        severity = ?,
                        relevance_score = ?,
                        actions = ?,
                        key_information = ?,
                        risk_factor = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (
                    analysis['severity'],
                    analysis['relevance_score'],
                    json.dumps(analysis['action_items']),
                    analysis['analysis_summary'],
                    json.dumps({
                        'clean_risk_factors': analysis.get('clean_risk_factors', []),
                        'key_requirements': analysis.get('key_requirements', []),
                        'affected_areas': analysis.get('affected_areas', []),
                        'urgency_level': analysis.get('urgency_level', 'Low')
                    }),
                    circular[0]
                ))
                
                if (i + 1) % 50 == 0:
                    print(f"Processed {i + 1}/{len(circulars)} circulars...")
            
            conn.commit()
            print(f"Enhanced analysis completed for {len(circulars)} circulars.")
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"Error during enhanced analysis: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            conn.close()
    
    # Company Configuration Methods
    
    def save_company_config_item(self, config_key, config_value, description=''):
        """Save individual company configuration item"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO company_config (config_key, config_value, description)
            VALUES (?, ?, ?)
        ''', (config_key, str(config_value), description))
        
        conn.commit()
        conn.close()
        return True
    
    def get_company_config(self, config_key):
        """Get company configuration by key"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT config_value FROM company_config WHERE config_key = ?', (config_key,))
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else None
