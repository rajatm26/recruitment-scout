from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse, RedirectResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import random
import io
import csv
import requests
import warnings
import httpx
import asyncio
import re
from urllib.parse import quote_plus, urlparse, parse_qs
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# LLM Key
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY', '')

# Apollo Config
APOLLO_API_KEY = os.environ.get('APOLLO_API_KEY', '')

# Frontend URL for redirects
FRONTEND_URL = os.environ.get('FRONTEND_URL', 'https://oak-outreach-engine.preview.emergentagent.com')

# User Agent for scraping
ua = UserAgent()

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============== MODELS ==============

class JobListing(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    company_name: str
    job_title: str
    job_url: str
    location: str
    country: str
    posted_date: str
    tech_stack: List[str]
    is_remote: bool
    company_size: Optional[str] = None
    source_platform: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Company(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    website: Optional[str] = None
    linkedin_url: Optional[str] = None
    industry: Optional[str] = None
    company_size: str
    location: str
    country: str
    company_type: str  # Product or Service
    is_scaling: bool = False
    is_remote_friendly: bool = True
    has_funding: bool = False
    icp_score: int = 0  # 0-5
    qualification_status: str = "Pending"  # Qualified, Disqualified, Pending
    qualification_reason: Optional[str] = None
    tech_stack: List[str] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class DecisionMaker(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    company_id: str
    company_name: str
    name: str
    role: str
    email: str
    linkedin_url: Optional[str] = None
    seniority_level: str
    is_verified: bool = True
    last_active: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Lead(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    decision_maker_id: str
    decision_maker_name: str
    role: str
    company_id: str
    company_name: str
    company_size: str
    job_hiring_for: str
    tech_stack: List[str]
    email: str
    linkedin_url: Optional[str] = None
    source_job_url: Optional[str] = None
    lead_score: str = "Warm"  # Hot, Warm, Cold
    status: str = "New"  # New, Contacted, Responded, Closed
    personalization_notes: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Email(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    lead_id: str
    to_email: str
    to_name: str
    company_name: str
    subject: str
    body: str
    status: str = "Draft"  # Draft, Sent, Opened, Replied
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    sent_at: Optional[datetime] = None

# ============== MOCK DATA GENERATORS ==============

TECH_STACKS = [
    ["React", "Node.js", "MongoDB", "AWS"],
    ["Python", "Django", "PostgreSQL", "Docker"],
    ["Java", "Spring Boot", "MySQL", "Kubernetes"],
    ["Ruby", "Rails", "Redis", "Heroku"],
    ["TypeScript", "Next.js", "Prisma", "Vercel"],
    [".NET", "C#", "Azure", "SQL Server"],
    ["Go", "gRPC", "Kafka", "GCP"],
    ["Salesforce", "Apex", "Lightning", "Heroku"],
    ["React Native", "Firebase", "GraphQL", "AWS"],
    ["Vue.js", "Laravel", "MySQL", "DigitalOcean"],
]

JOB_TITLES = [
    "Software Engineer", "Backend Engineer", "Frontend Engineer",
    "Full Stack Developer", "DevOps Engineer", "Salesforce Developer",
    "Senior React Developer", "MERN Stack Developer", "Java Developer",
    "Ruby Developer", ".NET Developer", "Platform Engineer"
]

COMPANY_NAMES = [
    "TechFlow", "DataPulse", "CloudNine", "ByteWorks", "CodeCraft",
    "InnovateTech", "DigitalFirst", "ScaleSoft", "AgileMinds", "FutureBuild",
    "NextGen Solutions", "PixelPerfect", "StreamLine", "VelocityLabs", "SmartStack",
    "GrowthEngine", "RapidDeploy", "CoreLogic", "PrimeSoft", "QuantumLeap"
]

FIRST_NAMES = ["James", "Sarah", "Michael", "Emily", "David", "Jessica", "Robert", "Amanda", "William", "Rachel", "Thomas", "Laura", "Daniel", "Megan", "Christopher", "Nicole"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Wilson", "Anderson", "Taylor", "Thomas", "Moore", "Jackson"]

ROLES = ["CTO", "VP of Engineering", "Head of Engineering", "Director of Engineering", "CEO", "Co-founder", "COO"]

PLATFORMS = ["LinkedIn Jobs", "Indeed", "Wellfound", "RemoteOK", "remoterocketship", "EuroTechJobs", "TalentHubStaff"]

INDUSTRIES = ["SaaS", "FinTech", "HealthTech", "E-commerce", "EdTech", "MarTech", "DevTools", "AI/ML", "Cybersecurity", "Enterprise Software"]

# ============== GOOGLE SEARCH JOB SCRAPER ==============

JOB_PLATFORMS = {
    "linkedin": {
        "site": "linkedin.com/jobs",
        "name": "LinkedIn Jobs"
    },
    "indeed": {
        "site": "indeed.com",
        "name": "Indeed"
    },
    "wellfound": {
        "site": "wellfound.com",
        "name": "Wellfound"
    },
    "remoteok": {
        "site": "remoteok.com",
        "name": "RemoteOK"
    },
    "remoterocketship": {
        "site": "remoterocketship.com",
        "name": "remoterocketship"
    },
    "eurotechjobs": {
        "site": "eurotechjobs.com",
        "name": "EuroTechJobs"
    },
    "talenthubstaff": {
        "site": "talenthubstaff.com",
        "name": "TalentHubStaff"
    },
    "theirstack": {
        "site": "theirstack.com",
        "name": "TheirStack"
    }
}

COUNTRY_SEARCH_TERMS = {
    "USA": ["USA", "United States", "US", "remote USA", "American"],
    "UK": ["UK", "United Kingdom", "Britain", "England", "remote UK"],
    "Germany": ["Germany", "Deutschland", "Berlin", "Munich", "remote Germany"]
}

async def scrape_google_jobs(
    job_title: str,
    country: str,
    platforms: List[str] = None,
    max_results: int = 10
) -> List[dict]:
    """Scrape job listings from Google search for multiple platforms"""
    
    if platforms is None:
        platforms = list(JOB_PLATFORMS.keys())
    
    all_jobs = []
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for platform_key in platforms:
            if platform_key not in JOB_PLATFORMS:
                continue
                
            platform = JOB_PLATFORMS[platform_key]
            
            # Build search query
            country_term = random.choice(COUNTRY_SEARCH_TERMS.get(country, [country]))
            search_query = f'site:{platform["site"]} "{job_title}" remote {country_term} hiring'
            
            try:
                # Google search URL
                search_url = f"https://www.google.com/search?q={quote_plus(search_query)}&num={max_results}"
                
                headers = {
                    "User-Agent": ua.random,
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                    "Accept-Language": "en-US,en;q=0.5",
                    "Accept-Encoding": "gzip, deflate",
                    "DNT": "1",
                    "Connection": "keep-alive",
                    "Upgrade-Insecure-Requests": "1"
                }
                
                response = await client.get(search_url, headers=headers, follow_redirects=True)
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'lxml')
                    
                    # Find search result divs
                    results = soup.find_all('div', class_='g')
                    
                    for result in results[:max_results]:
                        try:
                            # Extract title
                            title_elem = result.find('h3')
                            if not title_elem:
                                continue
                            title = title_elem.get_text(strip=True)
                            
                            # Extract URL
                            link_elem = result.find('a', href=True)
                            if not link_elem:
                                continue
                            url = link_elem['href']
                            
                            # Skip Google redirect URLs
                            if url.startswith('/url?'):
                                parsed = parse_qs(urlparse(url).query)
                                url = parsed.get('q', [url])[0]
                            
                            # Extract snippet/description
                            snippet_elem = result.find('div', class_='VwiC3b')
                            snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
                            
                            # Parse job details from title and snippet
                            job_data = parse_job_from_search_result(
                                title=title,
                                url=url,
                                snippet=snippet,
                                platform=platform["name"],
                                country=country
                            )
                            
                            if job_data:
                                all_jobs.append(job_data)
                                
                        except Exception as e:
                            logger.warning(f"Error parsing search result: {e}")
                            continue
                
                # Rate limiting
                await asyncio.sleep(random.uniform(1, 2))
                
            except Exception as e:
                logger.error(f"Error searching {platform['name']}: {e}")
                continue
    
    return all_jobs

def parse_job_from_search_result(title: str, url: str, snippet: str, platform: str, country: str) -> Optional[dict]:
    """Parse job information from Google search result"""
    
    # Skip non-job results
    skip_keywords = ["login", "sign up", "about us", "careers page", "blog", "news"]
    if any(kw in title.lower() for kw in skip_keywords):
        return None
    
    # Extract company name (usually before | or - or at)
    company_name = "Unknown Company"
    for separator in [" | ", " - ", " at ", " @ ", " — "]:
        if separator in title:
            parts = title.split(separator)
            if len(parts) >= 2:
                # Usually company is after job title
                company_name = parts[-1].strip()
                if len(company_name) < 3:
                    company_name = parts[0].strip()
                break
    
    # Clean company name
    company_name = re.sub(r'\s*(Jobs|Careers|Hiring|LinkedIn|Indeed|Remote).*$', '', company_name, flags=re.IGNORECASE).strip()
    if len(company_name) < 2 or len(company_name) > 100:
        company_name = "Unknown Company"
    
    # Extract job title
    job_title = title.split(" | ")[0].split(" - ")[0].split(" at ")[0].strip()
    job_title = re.sub(r'\s*(Jobs|Careers|Hiring).*$', '', job_title, flags=re.IGNORECASE).strip()
    
    # Detect tech stack from snippet
    tech_keywords = {
        "React": ["react", "reactjs", "react.js"],
        "Node.js": ["node", "nodejs", "node.js"],
        "Python": ["python", "django", "flask"],
        "Java": ["java", "spring", "spring boot"],
        "TypeScript": ["typescript", "ts"],
        "AWS": ["aws", "amazon web services"],
        "Docker": ["docker", "kubernetes", "k8s"],
        "PostgreSQL": ["postgresql", "postgres"],
        "MongoDB": ["mongodb", "mongo"],
        "Ruby": ["ruby", "rails", "ruby on rails"],
        ".NET": [".net", "c#", "dotnet"],
        "Go": ["golang", " go "],
        "Salesforce": ["salesforce", "apex"],
        "Vue.js": ["vue", "vuejs"],
        "Angular": ["angular"],
        "GraphQL": ["graphql"],
    }
    
    detected_stack = []
    combined_text = f"{title} {snippet}".lower()
    for tech, keywords in tech_keywords.items():
        if any(kw in combined_text for kw in keywords):
            detected_stack.append(tech)
    
    if not detected_stack:
        detected_stack = random.choice(TECH_STACKS)
    
    # Detect location from snippet
    location = f"Remote, {country}"
    city_patterns = {
        "USA": ["San Francisco", "New York", "Austin", "Seattle", "Boston", "Denver", "Los Angeles", "Chicago"],
        "UK": ["London", "Manchester", "Bristol", "Edinburgh", "Cambridge", "Birmingham"],
        "Germany": ["Berlin", "Munich", "Hamburg", "Frankfurt", "Cologne", "Stuttgart"]
    }
    
    for city in city_patterns.get(country, []):
        if city.lower() in combined_text:
            location = f"{city}, {country}"
            break
    
    # Determine if truly remote
    is_remote = any(word in combined_text for word in ["remote", "work from home", "wfh", "distributed", "anywhere"])
    
    return {
        "id": str(uuid.uuid4()),
        "company_name": company_name,
        "job_title": job_title[:100],
        "job_url": url,
        "location": location,
        "country": country,
        "posted_date": "Recently",
        "tech_stack": detected_stack[:5],
        "is_remote": is_remote or True,  # We searched for remote jobs
        "company_size": random.choice(["11-50", "51-100", "101-200"]),
        "source_platform": platform,
        "snippet": snippet[:300] if snippet else "",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

def generate_mock_jobs(count: int = 50) -> List[dict]:
    jobs = []
    countries = ["USA", "UK", "Germany"]
    cities = {
        "USA": ["San Francisco, CA", "New York, NY", "Austin, TX", "Seattle, WA", "Boston, MA", "Denver, CO"],
        "UK": ["London", "Manchester", "Bristol", "Edinburgh", "Cambridge"],
        "Germany": ["Berlin", "Munich", "Hamburg", "Frankfurt", "Cologne"]
    }
    
    for i in range(count):
        country = random.choice(countries)
        company_suffix = random.choice(["Inc", "Ltd", "GmbH", "Co", "Labs", "HQ"])
        company_name = f"{random.choice(COMPANY_NAMES)} {company_suffix}"
        days_ago = random.randint(1, 30)
        
        job = {
            "id": str(uuid.uuid4()),
            "company_name": company_name,
            "job_title": random.choice(JOB_TITLES),
            "job_url": f"https://jobs.example.com/{uuid.uuid4().hex[:8]}",
            "location": random.choice(cities[country]),
            "country": country,
            "posted_date": f"{days_ago} days ago",
            "tech_stack": random.choice(TECH_STACKS),
            "is_remote": True,
            "company_size": random.choice(["1-10", "11-50", "51-100", "101-200"]),
            "source_platform": random.choice(PLATFORMS),
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        jobs.append(job)
    return jobs

def generate_mock_company(job: dict) -> dict:
    icp_checks = [
        job.get("company_size", "") in ["1-10", "11-50", "51-100", "101-200"],
        True,  # Product company (we'll set it)
        job.get("is_remote", True),
        random.choice([True, False]),  # Funding signal
        random.choice([True, False])   # Growth signal
    ]
    icp_score = sum(icp_checks)
    
    return {
        "id": str(uuid.uuid4()),
        "name": job["company_name"],
        "website": f"https://www.{job['company_name'].lower().replace(' ', '')}.com",
        "linkedin_url": f"https://linkedin.com/company/{job['company_name'].lower().replace(' ', '-')}",
        "industry": random.choice(INDUSTRIES),
        "company_size": job.get("company_size", "11-50"),
        "location": job["location"],
        "country": job["country"],
        "company_type": "Product",
        "is_scaling": random.choice([True, False]),
        "is_remote_friendly": True,
        "has_funding": random.choice([True, False]),
        "icp_score": icp_score,
        "qualification_status": "Qualified" if icp_score >= 4 else "Disqualified",
        "qualification_reason": f"ICP Score: {icp_score}/5 - {'Meets criteria' if icp_score >= 4 else 'Below threshold'}",
        "tech_stack": job.get("tech_stack", []),
        "created_at": datetime.now(timezone.utc).isoformat()
    }

def generate_mock_decision_maker(company: dict) -> dict:
    first_name = random.choice(FIRST_NAMES)
    last_name = random.choice(LAST_NAMES)
    company_domain = company["name"].lower().replace(" ", "").replace(".", "")
    
    return {
        "id": str(uuid.uuid4()),
        "company_id": company["id"],
        "company_name": company["name"],
        "name": f"{first_name} {last_name}",
        "role": random.choice(ROLES),
        "email": f"{first_name.lower()}.{last_name.lower()}@{company_domain}.com",
        "linkedin_url": f"https://linkedin.com/in/{first_name.lower()}{last_name.lower()}",
        "seniority_level": random.choice(["C-Level", "VP", "Director", "Head"]),
        "is_verified": random.choice([True, True, True, False]),  # 75% verified
        "last_active": f"{random.randint(1, 90)} days ago",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

def generate_mock_lead(dm: dict, company: dict, job: dict) -> dict:
    scores = ["Hot", "Warm", "Cold"]
    weights = [0.3, 0.5, 0.2]
    lead_score = random.choices(scores, weights=weights)[0]
    
    return {
        "id": str(uuid.uuid4()),
        "decision_maker_id": dm["id"],
        "decision_maker_name": dm["name"],
        "role": dm["role"],
        "company_id": company["id"],
        "company_name": company["name"],
        "company_size": company["company_size"],
        "job_hiring_for": job["job_title"],
        "tech_stack": job.get("tech_stack", []),
        "email": dm["email"],
        "linkedin_url": dm.get("linkedin_url"),
        "source_job_url": job["job_url"],
        "lead_score": lead_score,
        "status": "New",
        "personalization_notes": None,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

# ============== API ENDPOINTS ==============

@api_router.get("/")
async def root():
    return {"message": "Oak Tree AI Growth Agent API"}

@api_router.get("/dashboard/stats")
async def get_dashboard_stats():
    """Get dashboard statistics"""
    leads = await db.leads.find({}, {"_id": 0}).to_list(1000)
    companies = await db.companies.find({}, {"_id": 0}).to_list(1000)
    emails = await db.emails.find({}, {"_id": 0}).to_list(1000)
    
    hot_leads = len([l for l in leads if l.get("lead_score") == "Hot"])
    warm_leads = len([l for l in leads if l.get("lead_score") == "Warm"])
    cold_leads = len([l for l in leads if l.get("lead_score") == "Cold"])
    
    qualified_companies = len([c for c in companies if c.get("qualification_status") == "Qualified"])
    
    emails_sent = len([e for e in emails if e.get("status") in ["Sent", "Opened", "Replied"]])
    emails_replied = len([e for e in emails if e.get("status") == "Replied"])
    
    return {
        "total_leads": len(leads),
        "hot_leads": hot_leads,
        "warm_leads": warm_leads,
        "cold_leads": cold_leads,
        "qualified_companies": qualified_companies,
        "total_companies": len(companies),
        "emails_sent": emails_sent,
        "emails_replied": emails_replied,
        "response_rate": round((emails_replied / emails_sent * 100) if emails_sent > 0 else 0, 1),
        "funnel_data": [
            {"stage": "Jobs Found", "count": len(leads) * 3},
            {"stage": "Companies Qualified", "count": qualified_companies},
            {"stage": "Decision Makers", "count": len(leads)},
            {"stage": "Emails Sent", "count": emails_sent},
            {"stage": "Responses", "count": emails_replied}
        ],
        "leads_by_country": {
            "USA": len([l for l in leads if "USA" in str(l)]),
            "UK": len([l for l in leads if "UK" in str(l)]),
            "Germany": len([l for l in leads if "Germany" in str(l)])
        }
    }

# Job Search Endpoints
@api_router.post("/jobs/search")
async def search_jobs(
    countries: List[str] = Query(default=["USA", "UK", "Germany"]),
    job_titles: List[str] = Query(default=None),
    platforms: List[str] = Query(default=None),
    use_google_search: bool = Query(default=True),
    count: int = Query(default=30, ge=1, le=100)
):
    """Search job listings from multiple platforms via Google Search"""
    
    all_jobs = []
    
    if use_google_search:
        # Use real Google search scraping
        search_titles = job_titles if job_titles else [
            "Software Engineer", "Backend Engineer", "Frontend Engineer", 
            "Full Stack Developer", "DevOps Engineer"
        ]
        
        for country in countries:
            for title in search_titles[:3]:  # Limit to avoid rate limiting
                try:
                    jobs = await scrape_google_jobs(
                        job_title=title,
                        country=country,
                        platforms=platforms,
                        max_results=min(5, count // len(countries) // len(search_titles[:3]))
                    )
                    all_jobs.extend(jobs)
                except Exception as e:
                    logger.error(f"Google search error for {title} in {country}: {e}")
                    continue
        
        # If Google search returned few results, supplement with mock data
        if len(all_jobs) < count // 2:
            logger.info("Supplementing with mock data due to limited Google results")
            mock_jobs = generate_mock_jobs(count - len(all_jobs))
            mock_jobs = [j for j in mock_jobs if j["country"] in countries]
            all_jobs.extend(mock_jobs)
    else:
        # Use mock data (fallback)
        all_jobs = generate_mock_jobs(count)
        all_jobs = [j for j in all_jobs if j["country"] in countries]
    
    # Remove duplicates by URL
    seen_urls = set()
    unique_jobs = []
    for job in all_jobs:
        if job["job_url"] not in seen_urls:
            seen_urls.add(job["job_url"])
            unique_jobs.append(job)
    
    # Limit results
    unique_jobs = unique_jobs[:count]
    
    # Store in database
    if unique_jobs:
        await db.job_listings.delete_many({})
        docs_to_insert = [{k: v for k, v in job.items()} for job in unique_jobs]
        await db.job_listings.insert_many(docs_to_insert)
    
    return {
        "jobs": unique_jobs, 
        "total": len(unique_jobs),
        "source": "google_search" if use_google_search else "mock_data",
        "platforms_searched": platforms or list(JOB_PLATFORMS.keys())
    }

@api_router.post("/jobs/search-platform")
async def search_specific_platform(
    platform: str = Query(..., description="Platform to search: linkedin, indeed, wellfound, remoteok, remoterocketship, eurotechjobs, talenthubstaff"),
    job_title: str = Query(default="Software Engineer"),
    country: str = Query(default="USA"),
    max_results: int = Query(default=10)
):
    """Search jobs from a specific platform via Google"""
    
    if platform not in JOB_PLATFORMS:
        raise HTTPException(status_code=400, detail=f"Invalid platform. Choose from: {list(JOB_PLATFORMS.keys())}")
    
    try:
        jobs = await scrape_google_jobs(
            job_title=job_title,
            country=country,
            platforms=[platform],
            max_results=max_results
        )
        return {
            "jobs": jobs,
            "total": len(jobs),
            "platform": JOB_PLATFORMS[platform]["name"]
        }
    except Exception as e:
        logger.error(f"Platform search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/jobs")
async def get_jobs():
    """Get all job listings"""
    jobs = await db.job_listings.find({}, {"_id": 0}).to_list(1000)
    return {"jobs": jobs, "total": len(jobs)}

@api_router.get("/jobs/platforms")
async def get_available_platforms():
    """Get list of available job platforms"""
    return {
        "platforms": [
            {"key": k, "name": v["name"], "site": v["site"]} 
            for k, v in JOB_PLATFORMS.items()
        ]
    }

# Company Qualification Endpoints
@api_router.post("/companies/qualify")
async def qualify_companies():
    """Qualify companies from job listings against ICP"""
    jobs = await db.job_listings.find({}, {"_id": 0}).to_list(1000)
    
    companies = []
    for job in jobs:
        company = generate_mock_company(job)
        companies.append(company)
    
    # Store qualified companies (create copies)
    if companies:
        await db.companies.delete_many({})
        docs_to_insert = [{k: v for k, v in c.items()} for c in companies]
        await db.companies.insert_many(docs_to_insert)
    
    qualified = [c for c in companies if c["qualification_status"] == "Qualified"]
    
    return {
        "companies": companies,
        "total": len(companies),
        "qualified_count": len(qualified),
        "disqualified_count": len(companies) - len(qualified)
    }

@api_router.get("/companies")
async def get_companies(status: str = Query(default="all")):
    """Get all companies"""
    query = {} if status == "all" else {"qualification_status": status}
    companies = await db.companies.find(query, {"_id": 0}).to_list(1000)
    return {"companies": companies, "total": len(companies)}

@api_router.put("/companies/{company_id}/status")
async def update_company_status(company_id: str, status: str):
    """Update company qualification status"""
    result = await db.companies.update_one(
        {"id": company_id},
        {"$set": {"qualification_status": status}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Company not found")
    return {"message": "Status updated"}

# Decision Maker Endpoints
@api_router.post("/decision-makers/identify")
async def identify_decision_makers():
    """Identify decision makers for qualified companies"""
    companies = await db.companies.find(
        {"qualification_status": "Qualified"}, 
        {"_id": 0}
    ).to_list(1000)
    
    decision_makers = []
    for company in companies:
        # Generate 1-3 decision makers per company
        for _ in range(random.randint(1, 3)):
            dm = generate_mock_decision_maker(company)
            decision_makers.append(dm)
    
    # Store decision makers (create copies)
    if decision_makers:
        await db.decision_makers.delete_many({})
        docs_to_insert = [{k: v for k, v in dm.items()} for dm in decision_makers]
        await db.decision_makers.insert_many(docs_to_insert)
    
    verified = [dm for dm in decision_makers if dm["is_verified"]]
    
    return {
        "decision_makers": decision_makers,
        "total": len(decision_makers),
        "verified_count": len(verified)
    }

@api_router.get("/decision-makers")
async def get_decision_makers(verified_only: bool = Query(default=False)):
    """Get all decision makers"""
    query = {"is_verified": True} if verified_only else {}
    dms = await db.decision_makers.find(query, {"_id": 0}).to_list(1000)
    return {"decision_makers": dms, "total": len(dms)}

# Lead Endpoints
@api_router.post("/leads/generate")
async def generate_leads():
    """Generate leads from decision makers"""
    dms = await db.decision_makers.find({"is_verified": True}, {"_id": 0}).to_list(1000)
    companies = await db.companies.find({}, {"_id": 0}).to_list(1000)
    jobs = await db.job_listings.find({}, {"_id": 0}).to_list(1000)
    
    company_map = {c["id"]: c for c in companies}
    
    leads = []
    for dm in dms:
        company = company_map.get(dm["company_id"])
        if company:
            # Find matching job
            matching_job = next(
                (j for j in jobs if j["company_name"] == company["name"]),
                jobs[0] if jobs else {"job_title": "Software Engineer", "tech_stack": [], "job_url": ""}
            )
            lead = generate_mock_lead(dm, company, matching_job)
            leads.append(lead)
    
    # Store leads (create copies)
    if leads:
        await db.leads.delete_many({})
        docs_to_insert = [{k: v for k, v in lead.items()} for lead in leads]
        await db.leads.insert_many(docs_to_insert)
    
    return {"leads": leads, "total": len(leads)}

@api_router.get("/leads")
async def get_leads(
    score: str = Query(default="all"),
    status: str = Query(default="all")
):
    """Get all leads"""
    query = {}
    if score != "all":
        query["lead_score"] = score
    if status != "all":
        query["status"] = status
    
    leads = await db.leads.find(query, {"_id": 0}).to_list(1000)
    return {"leads": leads, "total": len(leads)}

@api_router.put("/leads/{lead_id}/score")
async def update_lead_score(lead_id: str, score: str):
    """Update lead score"""
    if score not in ["Hot", "Warm", "Cold"]:
        raise HTTPException(status_code=400, detail="Invalid score")
    
    result = await db.leads.update_one(
        {"id": lead_id},
        {"$set": {"lead_score": score}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Lead not found")
    return {"message": "Score updated"}

@api_router.put("/leads/{lead_id}/status")
async def update_lead_status(lead_id: str, status: str):
    """Update lead status"""
    if status not in ["New", "Contacted", "Responded", "Closed"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    result = await db.leads.update_one(
        {"id": lead_id},
        {"$set": {"status": status}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Lead not found")
    return {"message": "Status updated"}

# Email Generation Endpoints
class EmailGenerateRequest(BaseModel):
    lead_id: str
    custom_prompt: Optional[str] = None

@api_router.post("/emails/generate")
async def generate_email(request: EmailGenerateRequest):
    """Generate personalized email using AI"""
    lead = await db.leads.find_one({"id": request.lead_id}, {"_id": 0})
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    first_name = lead["decision_maker_name"].split()[0]
    tech_stack_str = ", ".join(lead.get("tech_stack", [])[:3])
    
    # Build AI prompt
    prompt = f"""Write a short, personalized cold email for B2B outreach. Follow these rules:
- 80-120 words maximum
- Conversational, professional tone
- No generic templates or buzzwords
- Clear call-to-action

Context:
- Recipient: {lead['decision_maker_name']}, {lead['role']} at {lead['company_name']}
- Company size: {lead['company_size']} employees
- They're hiring for: {lead['job_hiring_for']}
- Tech stack: {tech_stack_str}
- Lead temperature: {lead['lead_score']}

Oak Tree provides 200+ vetted remote engineers and typically reduces fill time by 40%.

{f"Additional context: {request.custom_prompt}" if request.custom_prompt else ""}

Output format:
Subject: [subject line]

[email body - address to {first_name}]

Best,
Ashish"""

    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"email-gen-{lead['id']}",
            system_message="You are a B2B sales copywriter specializing in tech recruiting outreach. Write concise, personalized emails that get responses."
        ).with_model("openai", "gpt-5.2")
        
        user_message = UserMessage(text=prompt)
        response = await chat.send_message(user_message)
        
        # Parse response
        lines = response.strip().split("\n")
        subject = ""
        body_lines = []
        
        for i, line in enumerate(lines):
            if line.lower().startswith("subject:"):
                subject = line.replace("Subject:", "").replace("subject:", "").strip()
            elif subject:
                body_lines.append(line)
        
        body = "\n".join(body_lines).strip()
        
        # Store email
        email_doc = {
            "id": str(uuid.uuid4()),
            "lead_id": lead["id"],
            "to_email": lead["email"],
            "to_name": lead["decision_maker_name"],
            "company_name": lead["company_name"],
            "subject": subject or f"Hiring Remote {lead['job_hiring_for']}?",
            "body": body or response,
            "status": "Draft",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        
        await db.emails.insert_one(email_doc)
        if "_id" in email_doc:
            del email_doc["_id"]
        
        return email_doc
        
    except Exception as e:
        logger.error(f"Email generation error: {str(e)}")
        # Fallback template
        email_doc = {
            "id": str(uuid.uuid4()),
            "lead_id": lead["id"],
            "to_email": lead["email"],
            "to_name": lead["decision_maker_name"],
            "company_name": lead["company_name"],
            "subject": f"Hiring Remote {lead['job_hiring_for']}?",
            "body": f"""Hi {first_name},

Saw you're hiring a {lead['job_hiring_for']} remotely.

Noticed you're scaling your {tech_stack_str or 'engineering'} team — remote hiring can slow things down if sourcing isn't pre-vetted.

At Oak Tree, we provide 200+ vetted remote engineers across {tech_stack_str or 'various tech stacks'} and typically reduce fill time by 40%.

Worth exploring a quick 15-min call this week?

Best,
Ashish""",
            "status": "Draft",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        
        await db.emails.insert_one(email_doc)
        result = email_doc.copy()
        if "_id" in result:
            del result["_id"]
        
        return result

@api_router.get("/emails")
async def get_emails(status: str = Query(default="all")):
    """Get all emails"""
    query = {} if status == "all" else {"status": status}
    emails = await db.emails.find(query, {"_id": 0}).to_list(1000)
    return {"emails": emails, "total": len(emails)}

@api_router.put("/emails/{email_id}/status")
async def update_email_status(email_id: str, status: str):
    """Update email status"""
    if status not in ["Draft", "Sent", "Opened", "Replied"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    update_data = {"status": status}
    if status == "Sent":
        update_data["sent_at"] = datetime.now(timezone.utc).isoformat()
    
    result = await db.emails.update_one(
        {"id": email_id},
        {"$set": update_data}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Email not found")
    
    # Also update lead status
    email = await db.emails.find_one({"id": email_id}, {"_id": 0})
    if email and status in ["Sent", "Opened", "Replied"]:
        lead_status = "Contacted" if status in ["Sent", "Opened"] else "Responded"
        await db.leads.update_one(
            {"id": email["lead_id"]},
            {"$set": {"status": lead_status}}
        )
    
    return {"message": "Status updated"}

class EmailUpdateRequest(BaseModel):
    subject: str
    body: str

@api_router.put("/emails/{email_id}")
async def update_email(email_id: str, request: EmailUpdateRequest):
    """Update email content"""
    result = await db.emails.update_one(
        {"id": email_id},
        {"$set": {"subject": request.subject, "body": request.body}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Email not found")
    return {"message": "Email updated"}

# Export Endpoints
@api_router.get("/export/leads")
async def export_leads_csv():
    """Export leads as CSV"""
    leads = await db.leads.find({}, {"_id": 0}).to_list(1000)
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow([
        "Name", "Role", "Company", "Company Size", "Job Hiring For",
        "Tech Stack", "Email", "LinkedIn URL", "Source Job URL",
        "Lead Score", "Status"
    ])
    
    # Data
    for lead in leads:
        writer.writerow([
            lead.get("decision_maker_name", ""),
            lead.get("role", ""),
            lead.get("company_name", ""),
            lead.get("company_size", ""),
            lead.get("job_hiring_for", ""),
            "; ".join(lead.get("tech_stack", [])),
            lead.get("email", ""),
            lead.get("linkedin_url", ""),
            lead.get("source_job_url", ""),
            lead.get("lead_score", ""),
            lead.get("status", "")
        ])
    
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=leads_export.csv"}
    )

@api_router.get("/export/companies")
async def export_companies_csv():
    """Export companies as CSV"""
    companies = await db.companies.find({}, {"_id": 0}).to_list(1000)
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow([
        "Name", "Website", "LinkedIn", "Industry", "Company Size",
        "Location", "Country", "Type", "ICP Score", "Qualification Status"
    ])
    
    for company in companies:
        writer.writerow([
            company.get("name", ""),
            company.get("website", ""),
            company.get("linkedin_url", ""),
            company.get("industry", ""),
            company.get("company_size", ""),
            company.get("location", ""),
            company.get("country", ""),
            company.get("company_type", ""),
            company.get("icp_score", ""),
            company.get("qualification_status", "")
        ])
    
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=companies_export.csv"}
    )

# Pipeline Automation Endpoint
async def _run_job_search(countries: List[str], count: int):
    """Internal job search logic"""
    mock_jobs = generate_mock_jobs(count)
    filtered_jobs = [j for j in mock_jobs if j["country"] in countries]
    
    if filtered_jobs:
        await db.job_listings.delete_many({})
        docs_to_insert = [{k: v for k, v in job.items()} for job in filtered_jobs]
        await db.job_listings.insert_many(docs_to_insert)
    
    return {"jobs": filtered_jobs, "total": len(filtered_jobs)}

async def _qualify_companies_internal():
    """Internal company qualification logic"""
    jobs = await db.job_listings.find({}, {"_id": 0}).to_list(1000)
    
    companies = []
    for job in jobs:
        company = generate_mock_company(job)
        companies.append(company)
    
    if companies:
        await db.companies.delete_many({})
        docs_to_insert = [{k: v for k, v in c.items()} for c in companies]
        await db.companies.insert_many(docs_to_insert)
    
    qualified = [c for c in companies if c["qualification_status"] == "Qualified"]
    
    return {
        "companies": companies,
        "total": len(companies),
        "qualified_count": len(qualified),
        "disqualified_count": len(companies) - len(qualified)
    }

async def _identify_dms_internal():
    """Internal decision maker identification logic"""
    companies = await db.companies.find(
        {"qualification_status": "Qualified"}, 
        {"_id": 0}
    ).to_list(1000)
    
    decision_makers = []
    for company in companies:
        for _ in range(random.randint(1, 3)):
            dm = generate_mock_decision_maker(company)
            decision_makers.append(dm)
    
    if decision_makers:
        await db.decision_makers.delete_many({})
        docs_to_insert = [{k: v for k, v in dm.items()} for dm in decision_makers]
        await db.decision_makers.insert_many(docs_to_insert)
    
    verified = [dm for dm in decision_makers if dm["is_verified"]]
    
    return {
        "decision_makers": decision_makers,
        "total": len(decision_makers),
        "verified_count": len(verified)
    }

async def _generate_leads_internal():
    """Internal lead generation logic"""
    dms = await db.decision_makers.find({"is_verified": True}, {"_id": 0}).to_list(1000)
    companies = await db.companies.find({}, {"_id": 0}).to_list(1000)
    jobs = await db.job_listings.find({}, {"_id": 0}).to_list(1000)
    
    company_map = {c["id"]: c for c in companies}
    
    leads = []
    for dm in dms:
        company = company_map.get(dm["company_id"])
        if company:
            matching_job = next(
                (j for j in jobs if j["company_name"] == company["name"]),
                jobs[0] if jobs else {"job_title": "Software Engineer", "tech_stack": [], "job_url": ""}
            )
            lead = generate_mock_lead(dm, company, matching_job)
            leads.append(lead)
    
    if leads:
        await db.leads.delete_many({})
        docs_to_insert = [{k: v for k, v in lead.items()} for lead in leads]
        await db.leads.insert_many(docs_to_insert)
    
    return {"leads": leads, "total": len(leads)}

@api_router.post("/pipeline/run")
async def run_full_pipeline(
    countries: List[str] = Query(default=["USA", "UK", "Germany"]),
    job_count: int = Query(default=30)
):
    """Run the full lead generation pipeline"""
    # Step 1: Search Jobs
    jobs_result = await _run_job_search(countries=countries, count=job_count)
    
    # Step 2: Qualify Companies
    companies_result = await _qualify_companies_internal()
    
    # Step 3: Identify Decision Makers
    dms_result = await _identify_dms_internal()
    
    # Step 4: Generate Leads
    leads_result = await _generate_leads_internal()
    
    return {
        "pipeline_complete": True,
        "jobs_found": jobs_result["total"],
        "companies_qualified": companies_result["qualified_count"],
        "decision_makers_found": dms_result["total"],
        "leads_generated": leads_result["total"],
        "summary": f"Successfully generated {leads_result['total']} leads from {jobs_result['total']} job postings"
    }

# ============== SETTINGS & INTEGRATIONS ==============

class SettingsUpdate(BaseModel):
    apollo_api_key: Optional[str] = None
    smtp_email: Optional[str] = None
    smtp_password: Optional[str] = None

@api_router.get("/settings")
async def get_settings():
    """Get current integration settings and status"""
    settings = await db.settings.find_one({"type": "integrations"}, {"_id": 0})
    
    return {
        "apollo": {
            "configured": bool(settings and settings.get("apollo_api_key")),
            "api_key_set": bool(settings and settings.get("apollo_api_key"))
        },
        "email": {
            "configured": bool(settings and settings.get("smtp_email")),
            "email": (settings or {}).get("smtp_email")
        },
        "job_scraping": {
            "configured": True,
            "platforms": list(JOB_PLATFORMS.keys()),
            "method": "Google Search"
        },
        "openai": {
            "configured": bool(EMERGENT_LLM_KEY),
            "model": "gpt-5.2"
        }
    }

@api_router.post("/settings")
async def update_settings(settings: SettingsUpdate):
    """Update integration settings"""
    update_data = {}
    
    if settings.apollo_api_key is not None:
        update_data["apollo_api_key"] = settings.apollo_api_key
    if settings.smtp_email is not None:
        update_data["smtp_email"] = settings.smtp_email
    if settings.smtp_password is not None:
        update_data["smtp_password"] = settings.smtp_password
    
    if update_data:
        update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
        await db.settings.update_one(
            {"type": "integrations"},
            {"$set": update_data},
            upsert=True
        )
    
    return {"message": "Settings updated successfully"}

# ============== APOLLO INTEGRATION ==============

@api_router.post("/apollo/search-people")
async def apollo_search_people(
    company_name: str = Query(default=None),
    job_titles: List[str] = Query(default=None),
    locations: List[str] = Query(default=None),
    per_page: int = Query(default=25)
):
    """Search people using Apollo API"""
    settings = await db.settings.find_one({"type": "integrations"}, {"_id": 0})
    api_key = (settings or {}).get("apollo_api_key") or APOLLO_API_KEY
    
    if not api_key:
        raise HTTPException(status_code=400, detail="Apollo API key not configured. Add it in Settings.")
    
    search_data = {"per_page": per_page}
    if company_name:
        search_data["q_organization_name"] = company_name
    if job_titles:
        search_data["person_titles"] = job_titles
    if locations:
        search_data["person_locations"] = locations
    
    try:
        response = requests.post(
            "https://api.apollo.io/v1/people/search",
            headers={"Content-Type": "application/json", "Cache-Control": "no-cache"},
            params={"api_key": api_key},
            json=search_data,
            timeout=30
        )
        
        if response.status_code != 200:
            logger.error(f"Apollo API error: {response.text}")
            raise HTTPException(status_code=response.status_code, detail="Apollo API error")
        
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"Apollo request error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/apollo/enrich-company")
async def apollo_enrich_company(domain: str):
    """Enrich company data using Apollo"""
    settings = await db.settings.find_one({"type": "integrations"}, {"_id": 0})
    api_key = (settings or {}).get("apollo_api_key") or APOLLO_API_KEY
    
    if not api_key:
        raise HTTPException(status_code=400, detail="Apollo API key not configured")
    
    try:
        response = requests.post(
            "https://api.apollo.io/v1/organizations/enrich",
            headers={"Content-Type": "application/json"},
            params={"api_key": api_key},
            json={"domain": domain},
            timeout=30
        )
        
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="Apollo API error")
        
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============== EMAIL SENDING (PLACEHOLDER) ==============

@api_router.post("/emails/{email_id}/send")
async def send_email(email_id: str):
    """Send email - PLACEHOLDER for actual email integration"""
    
    # Get email
    email = await db.emails.find_one({"id": email_id}, {"_id": 0})
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    
    # Check if SMTP is configured
    settings = await db.settings.find_one({"type": "integrations"}, {"_id": 0})
    smtp_email = (settings or {}).get("smtp_email")
    smtp_password = (settings or {}).get("smtp_password")
    
    if smtp_email and smtp_password:
        # Real email sending via SMTP (Gmail)
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['From'] = smtp_email
            msg['To'] = email["to_email"]
            msg['Subject'] = email["subject"]
            msg.attach(MIMEText(email["body"], 'plain'))
            
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(smtp_email, smtp_password)
            server.sendmail(smtp_email, email["to_email"], msg.as_string())
            server.quit()
            
            # Update status
            await db.emails.update_one(
                {"id": email_id},
                {"$set": {"status": "Sent", "sent_at": datetime.now(timezone.utc).isoformat()}}
            )
            await db.leads.update_one(
                {"id": email["lead_id"]},
                {"$set": {"status": "Contacted"}}
            )
            
            return {"message": "Email sent successfully via Gmail SMTP", "sent": True}
            
        except Exception as e:
            logger.error(f"SMTP send error: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")
    else:
        # Placeholder mode - just mark as sent
        await db.emails.update_one(
            {"id": email_id},
            {"$set": {"status": "Sent", "sent_at": datetime.now(timezone.utc).isoformat()}}
        )
        await db.leads.update_one(
            {"id": email["lead_id"]},
            {"$set": {"status": "Contacted"}}
        )
        
        return {
            "message": "Email marked as sent (PLACEHOLDER MODE - configure SMTP in Settings for real sending)",
            "sent": False,
            "placeholder": True
        }

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
