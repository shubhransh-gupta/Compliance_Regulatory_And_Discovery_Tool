# 🏛️ DND Regulatory Monitoring System

An AI-powered Flask application that automatically monitors, scrapes, and analyzes regulatory circulars from Indian financial authorities (RBI and SEBI) with intelligent insights and actionable recommendations.

## ✨ Key Features

### 🤖 AI-Powered Analysis
- **OpenAI Integration**: Advanced PDF summary generation using GPT-3.5-turbo
- **Smart Actions**: AI-generated actionable insights for each regulatory document
- **Intelligent Risk Assessment**: Automated severity and risk factor classification
- **Fallback Mechanisms**: Works even without OpenAI API key

### 🎨 Enhanced UI/UX
- **Modern Animations**: Smooth transitions and hover effects
- **Gradient Cards**: Beautiful gradient-based statistics cards
- **Interactive Dashboard**: Enhanced table with expandable summaries
- **Real-time Notifications**: Toast notifications for user actions
- **Loading States**: Visual feedback for all async operations

### 📊 Advanced Dashboard Features
- **Actions Column**: View AI-generated recommended actions
- **Enhanced Filtering**: Advanced filter modal with multiple criteria
- **Smart Pagination**: Improved pagination with ellipsis
- **Status Management**: Easy status updates with visual feedback
- **Export Options**: Prepare for future export functionality

### 🔄 Automated Monitoring
- **24/7 Scraping**: Continuous monitoring of RBI and SEBI websites
- **PDF Processing**: Automatic text extraction from regulatory PDFs
- **Background Updates**: Scheduled updates every 6 hours
- **Smart Detection**: Incremental ID detection for new circulars

## 🏗️ Project Structure

```
DND/
├── 📄 app.py                    # Main Flask application (clean & modular)
├── 📄 test_system.py           # System testing script
├── 📄 requirements.txt         # Python dependencies
│
├── 📁 config/                  # Configuration files
│   ├── 📄 .env                # Environment variables (API keys)
│   └── 📄 .env.example        # Environment template
│
├── 📁 database/               # Database files
│   └── 📄 regulatory_monitor.db # SQLite database
│
├── 📁 backend/                # Backend services (modular architecture)
│   ├── 📄 __init__.py         # Package initialization
│   ├── 📄 config.py           # Configuration settings
│   ├── 📄 database.py         # Database management
│   ├── 📄 ai_service.py       # OpenAI integration & analysis
│   ├── 📄 scraper_service.py  # Web scraping functionality
│   ├── 📄 background_service.py # Background processing
│   ├── 📄 utils.py            # Utility functions
│   └── 📄 logger.py           # Logging configuration
│
├── 📁 templates/              # HTML templates
│   ├── 📄 base.html           # Base template with enhanced CSS support
│   ├── 📄 index.html          # Homepage
│   ├── 📄 setup.html          # Organization setup
│   └── 📄 dashboard.html      # Enhanced dashboard with animations
│
├── 📁 static/                 # Static assets
│   ├── 📁 css/               # Stylesheets
│   ├── 📁 js/                # JavaScript files
│   └── 📁 images/            # Images and icons
│
└── 📁 logs/                   # Application logs (auto-created)
    └── 📄 regulatory_monitor_YYYYMMDD.log
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- OpenAI API Key (optional but recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd DND
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up OpenAI API Key** (Optional)
   ```bash
   # Copy the environment template
   cp config/.env.example config/.env
   
   # Edit config/.env and add your OpenAI API key
   OPENAI_API_KEY=sk-proj-your-actual-key-here
   ```

4. **Test the system**
   ```bash
   python3 test_system.py
   ```

5. **Run the application**
   ```bash
   python3 app.py
   ```

6. **Access the application**
   - Open your browser and go to `http://localhost:8080`
   - The application will automatically initialize the database

## 🔧 Configuration

### OpenAI API Setup
1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create a new API key
3. Add it to your `config/.env` file:
   ```
   OPENAI_API_KEY=sk-proj-your-key-here
   ```

### Environment Variables
All configuration is managed in `config/.env`:
- `OPENAI_API_KEY`: Your OpenAI API key for AI-powered summaries

## 📱 Usage

### Dashboard Features
1. **View Circulars**: Browse all regulatory documents with pagination
2. **AI Summaries**: Click the eye icon to view AI-generated summaries
3. **Action Items**: View recommended actions for each circular
4. **Status Management**: Update circular status (New/Reviewed/Archived)
5. **Real-time Refresh**: Manually refresh to get latest circulars
6. **Advanced Filtering**: Filter by source, severity, status, and date

### Organization Setup
1. Go to `/setup` to configure your organization
2. Add business lines with relevant keywords
3. The system will automatically match circulars to business lines

## 🏗️ Backend Services Architecture

### 1. **app.py** - Main Application
- **Purpose**: Clean Flask routing and application initialization
- **Size**: Reduced from 800+ lines to ~110 lines
- **Responsibilities**: Route definitions, service initialization, API endpoints

### 2. **backend/config.py** - Configuration Management
- **Purpose**: Centralized configuration settings
- **Features**: Environment variable loading, default values, type safety

### 3. **backend/database.py** - Database Layer
- **Purpose**: All database operations
- **Features**: Connection management, CRUD operations, schema initialization

### 4. **backend/ai_service.py** - AI Integration
- **Purpose**: OpenAI-powered analysis
- **Features**: Summary generation, action extraction, fallback mechanisms

### 5. **backend/scraper_service.py** - Web Scraping
- **Purpose**: Regulatory website scraping
- **Features**: RBI/SEBI extraction, PDF processing, rate limiting

### 6. **backend/background_service.py** - Background Processing
- **Purpose**: Continuous monitoring
- **Features**: Scheduled updates, thread management, error recovery

### 7. **backend/utils.py** - Utility Functions
- **Purpose**: Common helper functions
- **Features**: Text processing, date extraction, URL validation

### 8. **backend/logger.py** - Logging System
- **Purpose**: Centralized logging
- **Features**: File and console logging, structured logging

## 🔄 Data Flow

```
1. app.py (Routes) 
   ↓
2. background_service.py (Orchestration)
   ↓
3. scraper_service.py (Data Collection)
   ↓
4. ai_service.py (Analysis)
   ↓
5. database.py (Storage)
   ↓
6. templates/ (Presentation)
```

## 📊 Key Improvements

### ✅ **Modularity**
- **90% Code Reduction** in main app.py (from 800+ to 110 lines)
- Separated concerns into focused modules
- Clean interfaces between components
- Easy to test and maintain

### ✅ **AI Integration**
- OpenAI GPT-3.5-turbo for intelligent summaries
- AI-generated actionable insights
- Smart risk assessment and severity classification
- Graceful fallbacks when AI is unavailable

### ✅ **Enhanced UI/UX**
- Modern animations and transitions
- Gradient-based statistics cards
- Interactive dashboard elements
- Real-time notifications and feedback
- Responsive design for all devices

### ✅ **Configuration Management**
- Centralized settings in `backend/config.py`
- Environment-based configuration
- Easy deployment across environments

### ✅ **Error Handling**
- Comprehensive error handling in each service
- Graceful fallbacks for AI services
- Structured logging for debugging

## 🛠️ Technical Stack

- **Backend**: Python Flask
- **Database**: SQLite (in `database/` folder)
- **AI**: OpenAI GPT-3.5-turbo
- **Web Scraping**: BeautifulSoup + Requests
- **PDF Processing**: PyPDF2
- **Frontend**: Bootstrap 5 + Font Awesome
- **Animations**: CSS3 + JavaScript

## 🧪 Testing

Run the comprehensive test suite:
```bash
python3 test_system.py
```

This tests all backend services and ensures the system works correctly.

## 🔮 Future Enhancements

- [ ] Task management system
- [ ] Email notifications
- [ ] Export to PDF/Excel
- [ ] Advanced analytics dashboard
- [ ] Multi-user support
- [ ] API endpoints for integrations
- [ ] Mobile app companion

## 🐛 Troubleshooting

### Common Issues

1. **OpenAI API Errors**
   - Ensure your API key is valid and has credits
   - Check the `config/.env` file configuration

2. **Scraping Issues**
   - Some websites may block requests; the system has fallback mechanisms
   - Check internet connectivity

3. **Database Issues**
   - Delete `database/regulatory_monitor.db` to reset the database
   - The system will recreate it automatically

## 🛠️ Development Workflow

### **Adding New Features**
1. Update `backend/config.py` for new settings
2. Create/modify relevant service in `backend/`
3. Update `app.py` routes if needed
4. Test with `test_system.py`

### **Database Changes**
1. Modify schema in `backend/database.py`
2. Add migration logic
3. Test with existing data

### **AI Enhancements**
1. Update `backend/ai_service.py`
2. Add new analysis methods
3. Update fallback mechanisms

## 📊 Performance Benefits

- **Reduced Memory Usage**: Modular loading
- **Faster Startup**: Optimized initialization
- **Better Error Recovery**: Isolated failures
- **Easier Debugging**: Structured logging
- **Maintainable Code**: Clear architecture

## 📄 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 Support

For issues and questions, please create an issue in the repository.

---

**Built with ❤️ for regulatory compliance automation**

The refactored architecture provides a solid foundation for future enhancements while maintaining all existing functionality with improved performance and maintainability.
