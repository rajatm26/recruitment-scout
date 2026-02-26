# Oak Tree AI Growth Agent - PRD

## Original Problem Statement
Build an autonomous AI Growth Agent for Oak Tree Software that:
- Identifies product companies in USA, UK, and Germany actively hiring remote engineers
- Generates personalized outreach emails to decision makers
- Executes all steps sequentially with decision logic and filtering
- Scrapes jobs from multiple platforms via SerpApi, Bright Data, or Google Search
- Processes legacy 250k company database with ICP matching

## Architecture

### Tech Stack
- **Frontend**: React 19 with Tailwind CSS, Shadcn/UI components
- **Backend**: FastAPI (Python 3.11)
- **Database**: MongoDB
- **AI Integration**: OpenAI GPT-5.2 via emergentintegrations library
- **Job Scraping**: SerpApi Google Jobs (primary), Bright Data (secondary), Google Search (fallback)

### Core Components
1. **Job Search Module** - Multi-source scraping (SerpApi > Bright Data > Google)
2. **Company Qualification** - ICP scoring from real job data
3. **Decision Maker Identification** - Apollo API integration
4. **Lead Generation** - Creates CRM-ready lead records
5. **AI Email Generator** - GPT-5.2 powered personalized emails
6. **Email Sending** - Gmail SMTP placeholder
7. **Old Data Manager** - Process 250k legacy records
8. **LinkedIn Background Scraper** - Async Bright Data LinkedIn scraper

## What's Been Implemented (Dec 2025)

### SerpApi Integration (NEW - Dec 2025) ✅
- ✅ SerpApi Google Jobs API integration
- ✅ Real job data from LinkedIn, Indeed, Glassdoor, Monster, etc.
- ✅ Tech stack detection from job descriptions
- ✅ API key configuration in Settings page
- ✅ Auto-fallback: SerpApi → Bright Data → Google Search

### Scraping Priority Order
1. **SerpApi** (Recommended) - Google Jobs aggregation, 100 free searches/month
2. **Bright Data** - LinkedIn Jobs scraper (requires active account)
3. **Google Search** - Direct scraping (may be rate-limited)

### Job Platforms Scraped - 8 Total
- ✅ LinkedIn Jobs (via Google Jobs)
- ✅ Indeed
- ✅ Glassdoor
- ✅ Monster
- ✅ RemoteOK
- ✅ Wellfound
- ✅ Built In
- ✅ Various other job boards

### Real Data Pipeline ✅
- ✅ Real job scraping (no mock data)
- ✅ Real company qualification from job data
- ✅ ICP scoring based on actual job attributes
- ✅ Tech stack detection from descriptions
- ✅ Company size estimation
- ✅ Remote job filtering

### LinkedIn Background Scraper
- ✅ Async trigger endpoint
- ✅ Status polling
- ✅ Results storage in MongoDB
- ✅ UI integration in Job Search page
- ⚠️ Requires active Bright Data account

### Backend APIs
- ✅ `/api/jobs/search` - Multi-source job scraping
- ✅ `/api/settings` - SerpApi, Bright Data, Apollo keys
- ✅ `/api/linkedin-scrape/trigger` - Background LinkedIn scrape
- ✅ `/api/linkedin-scrape/status` - Scrape progress
- ✅ `/api/linkedin-scrape/jobs` - LinkedIn job results
- ✅ `/api/pipeline/run` - Full pipeline execution
- ✅ All existing APIs for companies, leads, emails

### Frontend Pages
- ✅ Dashboard with real funnel data
- ✅ Job Search with source indicator and LinkedIn scraper
- ✅ Companies with ICP scoring from real data
- ✅ Decision Makers
- ✅ Email Generator with AI personalization
- ✅ Leads CRM
- ✅ Old Data Manager
- ✅ Settings with SerpApi, Bright Data, Apollo, Gmail

### Integrations Status
- ✅ **SerpApi** - Active (100 searches/month free)
- ✅ **OpenAI GPT-5.2** - Connected via Emergent key
- ⚠️ **Bright Data** - Account not active (customer inactive)
- ✅ **Apollo.io** - API key input ready
- ✅ **Gmail SMTP** - Placeholder mode

## Pipeline Results (Live)
- 72 Jobs Found
- 18 Companies Qualified
- 24 Decision Makers
- 24 Leads Generated
- 8 Hot Leads

## Prioritized Backlog

### P0 (Completed ✅)
- [x] SerpApi integration
- [x] Real data scraping (no mocks)
- [x] Multi-source fallback

### P1 (Next)
- [ ] Add Apollo API key for real decision maker data
- [ ] Configure Gmail SMTP for real email sending
- [ ] Upload 250k Excel file for processing

### P2 (Backlog)
- [ ] Activate Bright Data account for LinkedIn scraper
- [ ] Scheduled batch processing (cron job)
- [ ] Email tracking (opens, clicks)
- [ ] CRM integration (Zoho/Salesforce)
