# Oak Tree AI Growth Agent - PRD

## Original Problem Statement
Build an autonomous AI Growth Agent for Oak Tree Software that:
- Identifies product companies in USA, UK, and Germany actively hiring remote engineers
- Generates personalized outreach emails to decision makers
- Executes all steps sequentially with decision logic and filtering
- Scrapes jobs from 8 platforms via Google Search
- Processes legacy 250k company database with ICP matching

## Architecture

### Tech Stack
- **Frontend**: React 19 with Tailwind CSS, Shadcn/UI components
- **Backend**: FastAPI (Python 3.11)
- **Database**: MongoDB
- **AI Integration**: OpenAI GPT-5.2 via emergentintegrations library
- **Job Scraping**: Google Search (8 platforms, no API keys needed)

### Core Components
1. **Job Search Module** - Real-time Google Search scraping from 8 platforms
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

## What's Been Implemented (Jan 2026)

### Job Platforms Scraped (via Google Search) - 8 Total
- ✅ LinkedIn Jobs
- ✅ Indeed
- ✅ Wellfound
- ✅ RemoteOK
- ✅ remoterocketship
- ✅ EuroTechJobs
- ✅ TalentHubStaff
- ✅ **TheirStack** (NEW)

### Old Data Manager Module (NEW)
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
- ✅ `/api/jobs/search` - Google Search scraping (8 platforms)
- ✅ `/api/old-data/upload` - Excel file upload
- ✅ `/api/old-data/status` - Processing progress
- ✅ `/api/old-data/process-batch` - Trigger batch processing
- ✅ `/api/old-data/companies` - View old company records
- ✅ `/api/old-data/batch-size` - Update batch size
- ✅ All existing APIs for pipeline, leads, emails, etc.

### Frontend Pages
- ✅ Dashboard with stats, funnel visualization
- ✅ Job Search with 8 platform filters
- ✅ Companies with ICP scoring
- ✅ Decision Makers with role badges
- ✅ Email Generator with AI personalization
- ✅ Leads CRM with "OLD DATA" badge highlighting
- ✅ **Old Data Manager** (NEW) - Upload, process, track progress
- ✅ Settings with all integrations

### Integrations
- ✅ **OpenAI GPT-5.2** - Connected via Emergent key
- ✅ **Google Search** - Job scraping (8 platforms)
- ✅ **Apollo.io** - API key input ready
- ✅ **Gmail SMTP** - Placeholder mode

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

### P1 (High Priority)
- [ ] Scheduled batch processing (cron job)
- [ ] Email tracking (opens, clicks)
- [ ] Auto follow-up sequences

### P2 (Medium Priority)
- [ ] CRM integration (Zoho/Salesforce)
- [ ] Team collaboration
