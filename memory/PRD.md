# Oak Tree AI Growth Agent - PRD

## Original Problem Statement
Build an autonomous AI Growth Agent for Oak Tree Software that:
- Identifies product companies in USA, UK, and Germany actively hiring remote engineers
- Generates personalized outreach emails to decision makers
- Executes all steps sequentially with decision logic and filtering
- Scrapes jobs from 8 platforms via Google Search or Bright Data SERP API
- Processes legacy 250k company database with ICP matching

## Architecture

### Tech Stack
- **Frontend**: React 19 with Tailwind CSS, Shadcn/UI components
- **Backend**: FastAPI (Python 3.11)
- **Database**: MongoDB
- **AI Integration**: OpenAI GPT-5.2 via emergentintegrations library
- **Job Scraping**: Bright Data SERP API (primary) or Google Search (fallback)

### Core Components
1. **Job Search Module** - Bright Data SERP or Google Search scraping from 8 platforms
2. **Company Qualification** - ICP scoring (5-point scale)
3. **Decision Maker Identification** - Apollo API integration
4. **Lead Generation** - Creates CRM-ready lead records
5. **AI Email Generator** - GPT-5.2 powered personalized emails
6. **Email Sending** - Gmail SMTP placeholder
7. **Old Data Manager** - Process 250k legacy records
8. **Data Export** - CSV export for leads and companies

## User Personas
1. **Ashish (Founder)** - Primary user, runs outbound campaigns
2. **Sales Team** - Uses leads for outreach
3. **Marketing** - Analyzes conversion funnel data

## What's Been Implemented (Dec 2025)

### Bright Data Integration (NEW - Dec 2025)
- ✅ Bright Data SERP API integration for job scraping
- ✅ API key configuration in Settings page
- ✅ Automatic fallback to Google Search if Bright Data not configured
- ✅ SDK support (brightdata-sdk v2.2.1)
- ✅ Status indicator showing scraping method in Job Search page

### Job Platforms Scraped (via Bright Data/Google Search) - 8 Total
- ✅ LinkedIn Jobs
- ✅ Indeed
- ✅ Wellfound
- ✅ RemoteOK
- ✅ remoterocketship
- ✅ EuroTechJobs
- ✅ TalentHubStaff
- ✅ TheirStack

### Old Data Manager Module
- ✅ Excel file upload (.xlsx, .xls, .csv)
- ✅ Duplicate detection (skip existing companies)
- ✅ Auto-column mapping (company_name, website, industry, etc.)
- ✅ Google Search check for hiring signals
- ✅ ICP matching (USA/UK/Germany, 1-200 employees, product company)
- ✅ Batch processing with adjustable size (100-5000/batch)
- ✅ Auto-adjusting batch size based on performance
- ✅ Progress tracking with ETA
- ✅ Qualification reason highlighting
- ✅ Automatic lead creation for qualified old data
- ✅ "OLD DATA" remarks in leads

### Backend APIs
- ✅ `/api/jobs/search` - Bright Data SERP or Google Search scraping (8 platforms)
- ✅ `/api/settings` - Includes Bright Data API key configuration
- ✅ `/api/old-data/upload` - Excel file upload
- ✅ `/api/old-data/status` - Processing progress
- ✅ `/api/old-data/process-batch` - Trigger batch processing
- ✅ `/api/old-data/companies` - View old company records
- ✅ `/api/old-data/batch-size` - Update batch size
- ✅ All existing APIs for pipeline, leads, emails, etc.

### Frontend Pages
- ✅ Dashboard with stats, funnel visualization
- ✅ Job Search with 8 platform filters and source indicator
- ✅ Companies with ICP scoring
- ✅ Decision Makers with role badges
- ✅ Email Generator with AI personalization
- ✅ Leads CRM with "OLD DATA" badge highlighting
- ✅ Old Data Manager - Upload, process, track progress
- ✅ Settings with Bright Data, Apollo, Gmail, OpenAI integrations

### Integrations
- ✅ **OpenAI GPT-5.2** - Connected via Emergent key
- ✅ **Bright Data SERP API** - Professional web scraping (NEW)
- ✅ **Google Search** - Fallback job scraping
- ✅ **Apollo.io** - API key input ready
- ✅ **Gmail SMTP** - Placeholder mode

## Bright Data Integration Details (NEW)

### How It Works
1. User adds Bright Data API key in Settings page
2. Job Search automatically uses Bright Data SERP API when configured
3. Falls back to direct Google Search if not configured
4. Source indicator shows which method is being used

### Benefits of Bright Data
- Higher volume scraping without rate limits
- Better success rates and reliability
- Structured JSON responses
- Geographic targeting support

### Getting Started
1. Go to Settings page
2. Click "Bright Data Dashboard" link
3. Create API token with SERP access
4. Paste token and save

## Old Data Processing Details

### How It Works
1. Upload Excel file with company data
2. System detects columns and maps to schema
3. Duplicates are automatically skipped
4. Click "Process Batch" to start processing
5. Each company is checked via Google for hiring signals
6. Companies matching ICP criteria are marked "Qualified"
7. Qualified companies automatically become leads
8. Leads show "OLD DATA" badge with qualification reason

### Processing Speed
- Starting batch size: 500 companies/day
- Auto-adjusts based on performance:
  - Faster processing → batch size increases (up to 5000)
  - Slower/errors → batch size decreases (min 100)
- 250k records at 500/day = ~500 days
- At 2000/day = ~125 days

## Prioritized Backlog

### P0 (Next Sprint)
- [ ] Upload actual 250k Excel file
- [ ] Add Apollo API key for real DM data
- [ ] Configure Gmail SMTP for real sending
- [ ] Add Bright Data API key for production use

### P1 (High Priority)
- [ ] Scheduled batch processing (cron job)
- [ ] Email tracking (opens, clicks)
- [ ] Auto follow-up sequences

### P2 (Medium Priority)
- [ ] CRM integration (Zoho/Salesforce)
- [ ] Team collaboration
