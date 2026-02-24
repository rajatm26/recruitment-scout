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
3. **Decision Maker Identification** - Simulates Apollo integration for finding CTOs, VPs, Heads of Engineering
4. **Lead Generation** - Creates CRM-ready lead records with verified emails
5. **AI Email Generator** - GPT-5.2 powered personalized cold outreach emails
6. **Data Export** - CSV export for leads and companies

## User Personas
1. **Ashish (Founder)** - Primary user, runs outbound campaigns
2. **Sales Team** - Uses leads for outreach
3. **Marketing** - Analyzes conversion funnel data

## Core Requirements (Static)
- [ ] Target USA, UK, Germany only
- [ ] Exclude Asian countries
- [ ] Company size: 1-200 employees
- [ ] Remote-only job postings
- [ ] Product companies preferred (not service firms)
- [ ] ICP score ≥4 for qualification
- [ ] Verified emails only

## What's Been Implemented (Jan 2026)

### Backend APIs
- ✅ `/api/pipeline/run` - Full pipeline automation
- ✅ `/api/jobs/search` - Job search with filters
- ✅ `/api/companies/qualify` - Company ICP qualification
- ✅ `/api/decision-makers/identify` - DM identification
- ✅ `/api/leads/generate` - Lead generation
- ✅ `/api/emails/generate` - AI email generation (GPT-5.2)
- ✅ `/api/export/leads` - CSV export
- ✅ `/api/export/companies` - CSV export
- ✅ `/api/dashboard/stats` - Dashboard metrics

### Frontend Pages
- ✅ Dashboard with stats, funnel visualization, pipeline steps
- ✅ Job Search with country/size filters
- ✅ Companies with ICP scoring and qualification status
- ✅ Decision Makers with role badges and verification status
- ✅ Email Generator with AI personalization
- ✅ Leads CRM with score/status management and export

### Design System
- ✅ Forest Green primary color (trust & growth)
- ✅ Burnt Orange accent (hot leads, actions)
- ✅ Outfit font for headings, Inter for body
- ✅ Bento grid dashboard layout
- ✅ Dense data tables with proper spacing

## Prioritized Backlog

### P0 (Critical - Next Sprint)
- [ ] Real API integrations (LinkedIn, Apollo, Indeed)
- [ ] Gmail SMTP integration for sending emails
- [ ] Email scheduling and sequences

### P1 (High Priority)
- [ ] AI scoring (Hot/Warm/Cold) improvement
- [ ] Multi-channel sequences (Email + LinkedIn DM)
- [ ] Auto follow-up sequences (Day 3/7)
- [ ] CRM integration (Zoho/Salesforce)

### P2 (Medium Priority)
- [ ] Fill-time ROI calculator
- [ ] Email performance tracking (opens, clicks, replies)
- [ ] Team collaboration features
- [ ] Custom ICP criteria configuration

## Next Tasks
1. Integrate real Apollo API for decision maker data
2. Add Gmail SMTP for email sending
3. Implement email tracking (pixel tracking for opens)
4. Add LinkedIn integration for job scraping
5. Build automated follow-up sequences
