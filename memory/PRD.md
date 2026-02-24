# Oak Tree AI Growth Agent - PRD

## Original Problem Statement
Build an autonomous AI Growth Agent for Oak Tree Software that:
- Identifies product companies in USA, UK, and Germany actively hiring remote engineers
- Generates personalized outreach emails to decision makers
- Executes all steps sequentially with decision logic and filtering
- Includes job board intent research, company qualification, decision maker identification, contact extraction, AI personalization, and email generation

## Architecture

### Tech Stack
- **Frontend**: React 19 with Tailwind CSS, Shadcn/UI components
- **Backend**: FastAPI (Python 3.11)
- **Database**: MongoDB
- **AI Integration**: OpenAI GPT-5.2 via emergentintegrations library

### Core Components
1. **Job Search Module** - Simulates job board scraping from LinkedIn, Indeed, Wellfound, RemoteOK, remoterocketship
2. **Company Qualification** - ICP scoring (5-point scale) based on company type, size, remote-friendliness, funding, growth signals
3. **Decision Maker Identification** - Apollo API integration for finding CTOs, VPs, Heads of Engineering
4. **Lead Generation** - Creates CRM-ready lead records with verified emails
5. **AI Email Generator** - GPT-5.2 powered personalized cold outreach emails
6. **Gmail Integration** - OAuth-based email sending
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
- [x] Product companies preferred (not service firms)
- [x] ICP score ≥4 for qualification
- [x] Verified emails only

## What's Been Implemented (Jan 2026)

### Backend APIs
- ✅ `/api/pipeline/run` - Full pipeline automation
- ✅ `/api/jobs/search` - Job search with filters
- ✅ `/api/companies/qualify` - Company ICP qualification
- ✅ `/api/decision-makers/identify` - DM identification
- ✅ `/api/leads/generate` - Lead generation
- ✅ `/api/emails/generate` - AI email generation (GPT-5.2)
- ✅ `/api/emails/{id}/send` - Send email via Gmail
- ✅ `/api/export/leads` - CSV export
- ✅ `/api/export/companies` - CSV export
- ✅ `/api/dashboard/stats` - Dashboard metrics
- ✅ `/api/settings` - Integration settings management
- ✅ `/api/oauth/gmail/*` - Gmail OAuth flow
- ✅ `/api/oauth/linkedin/*` - LinkedIn OAuth flow
- ✅ `/api/apollo/*` - Apollo API integration

### Frontend Pages
- ✅ Dashboard with stats, funnel visualization, pipeline steps
- ✅ Job Search with country/size filters
- ✅ Companies with ICP scoring and qualification status
- ✅ Decision Makers with role badges and verification status
- ✅ Email Generator with AI personalization + Gmail sending
- ✅ Leads CRM with score/status management and export
- ✅ **Settings** with integration management (Apollo, Gmail, LinkedIn)

### Integrations
- ✅ **OpenAI GPT-5.2** - Connected via Emergent Universal Key
- ✅ **Apollo.io** - API key input ready
- ✅ **Gmail OAuth** - Full OAuth flow implemented
- ✅ **LinkedIn OAuth** - Full OAuth flow implemented

### Design System
- ✅ Forest Green primary color (trust & growth)
- ✅ Burnt Orange accent (hot leads, actions)
- ✅ Outfit font for headings, Inter for body
- ✅ Bento grid dashboard layout
- ✅ Dense data tables with proper spacing

## Prioritized Backlog

### P0 (Critical - Next Sprint)
- [ ] Test with real Apollo API key
- [ ] Test Gmail OAuth with real credentials
- [ ] LinkedIn job scraping implementation

### P1 (High Priority)
- [ ] AI scoring (Hot/Warm/Cold) improvement
- [ ] Multi-channel sequences (Email + LinkedIn DM)
- [ ] Auto follow-up sequences (Day 3/7)
- [ ] Email tracking (opens, clicks, replies)

### P2 (Medium Priority)
- [ ] Fill-time ROI calculator
- [ ] Team collaboration features
- [ ] Custom ICP criteria configuration
- [ ] CRM integration (Zoho/Salesforce)

## Next Tasks
1. User to provide Apollo API key for real decision maker data
2. User to create Google Cloud project and provide OAuth credentials
3. User to create LinkedIn Developer app and provide credentials
4. Test full flow with real integrations
