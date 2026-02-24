# Oak Tree AI Growth Agent - PRD

## Original Problem Statement
Build an autonomous AI Growth Agent for Oak Tree Software that:
- Identifies product companies in USA, UK, and Germany actively hiring remote engineers
- Generates personalized outreach emails to decision makers
- Executes all steps sequentially with decision logic and filtering
- Scrapes jobs from LinkedIn, Indeed, Wellfound, RemoteOK, remoterocketship, EuroTechJobs, TalentHubStaff via Google Search

## Architecture

### Tech Stack
- **Frontend**: React 19 with Tailwind CSS, Shadcn/UI components
- **Backend**: FastAPI (Python 3.11)
- **Database**: MongoDB
- **AI Integration**: OpenAI GPT-5.2 via emergentintegrations library
- **Job Scraping**: Google Search (no API keys needed)

### Core Components
1. **Job Search Module** - Real-time Google Search scraping from 7 platforms
2. **Company Qualification** - ICP scoring (5-point scale)
3. **Decision Maker Identification** - Apollo API integration
4. **Lead Generation** - Creates CRM-ready lead records
5. **AI Email Generator** - GPT-5.2 powered personalized emails
6. **Email Sending** - Gmail SMTP placeholder
7. **Data Export** - CSV export for leads and companies

## User Personas
1. **Ashish (Founder)** - Primary user, runs outbound campaigns
2. **Sales Team** - Uses leads for outreach
3. **Marketing** - Analyzes conversion funnel data

## Core Requirements (Static)
- [x] Target USA, UK, Germany only
- [x] Exclude Asian countries
- [x] Company size: 1-200 employees
- [x] Remote-only job postings
- [x] Product companies preferred
- [x] ICP score ≥4 for qualification

## What's Been Implemented (Jan 2026)

### Job Platforms Scraped (via Google Search)
- ✅ LinkedIn Jobs
- ✅ Indeed
- ✅ Wellfound
- ✅ RemoteOK
- ✅ remoterocketship
- ✅ EuroTechJobs
- ✅ TalentHubStaff

### Backend APIs
- ✅ `/api/jobs/search` - Google Search scraping with fallback
- ✅ `/api/jobs/platforms` - List all supported platforms
- ✅ `/api/companies/qualify` - Company ICP qualification
- ✅ `/api/decision-makers/identify` - DM identification
- ✅ `/api/leads/generate` - Lead generation
- ✅ `/api/emails/generate` - AI email generation (GPT-5.2)
- ✅ `/api/emails/{id}/send` - Email sending (SMTP placeholder)
- ✅ `/api/settings` - Integration settings
- ✅ `/api/apollo/*` - Apollo API endpoints
- ✅ `/api/export/*` - CSV exports

### Frontend Pages
- ✅ Dashboard with stats, funnel visualization
- ✅ Job Search with platform filters (7 platforms)
- ✅ Companies with ICP scoring
- ✅ Decision Makers with role badges
- ✅ Email Generator with AI personalization
- ✅ Leads CRM with export
- ✅ Settings with integration management

### Integrations
- ✅ **OpenAI GPT-5.2** - Connected via Emergent key
- ✅ **Google Search** - Job scraping (no API needed)
- ✅ **Apollo.io** - API key input ready
- ✅ **Gmail SMTP** - Placeholder mode (configure for real sending)

## Prioritized Backlog

### P0 (Next Sprint)
- [ ] Add Apollo API key and test real decision maker search
- [ ] Configure Gmail SMTP for real email sending

### P1 (High Priority)
- [ ] Email tracking (opens, clicks)
- [ ] Auto follow-up sequences
- [ ] Multi-channel outreach

### P2 (Medium Priority)
- [ ] CRM integration (Zoho/Salesforce)
- [ ] Team collaboration

## Next Tasks
1. User to provide Apollo API key for real DM data
2. User to configure Gmail App Password for real email sending
3. Test full pipeline with real integrations
