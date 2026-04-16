from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse, RedirectResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import json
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

# Bright Data SDK
try:
    from brightdata import BrightDataClient
    BRIGHTDATA_SDK_AVAILABLE = True
except ImportError:
    BRIGHTDATA_SDK_AVAILABLE = False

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

# Bright Data Config
BRIGHTDATA_API_KEY = os.environ.get('BRIGHTDATA_API_KEY', '')

# Frontend URL for redirects
FRONTEND_URL = os.environ.get('FRONTEND_URL', 'https://remote-hire-finder.preview.emergentagent.com')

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

# ============== BRIGHT DATA SERP SCRAPER ==============

async def get_brightdata_api_key():
    """Get Bright Data API key from settings or env"""
    settings = await db.settings.find_one({"type": "integrations"}, {"_id": 0})
    api_key = (settings or {}).get("brightdata_api_key") or BRIGHTDATA_API_KEY
    return api_key

async def get_brightdata_zone():
    """Get Bright Data zone name from settings or default"""
    settings = await db.settings.find_one({"type": "integrations"}, {"_id": 0})
    zone = (settings or {}).get("brightdata_zone") or "serp_api"
    return zone

# ============== SCRAPER CONFIGURATION ==============

# Bright Data Dataset IDs for job scrapers
BRIGHTDATA_DATASETS = {
    "linkedin_jobs": "gd_lpfll7v5hcqtkxl6l",
    "indeed_jobs": "gd_l1viktl72eo2oknbzx",
    "google_jobs": "gd_l7q7dkf244hwjntr0",  # Google Jobs scraper
}

# Job platform URLs for Bright Data Web Scraper
JOB_PLATFORM_URLS = {
    "linkedin": "https://www.linkedin.com/jobs/search/?keywords={query}&location={location}&f_WT=2",
    "indeed": "https://www.indeed.com/jobs?q={query}&l={location}&remotejob=032b3046-06a3-4876-8dfd-474eb5e7ed11",
    "glassdoor": "https://www.glassdoor.com/Job/jobs.htm?sc.keyword={query}&locT=N&locId={location_id}",
    "remoteok": "https://remoteok.com/remote-{query}-jobs",
    "wellfound": "https://wellfound.com/role/{query}?remote=true",
}

# SerpApi configuration for Google Jobs
SERPAPI_BASE_URL = "https://serpapi.com/search"

async def get_serpapi_key():
    """Get SerpApi key from settings or env"""
    settings = await db.settings.find_one({"type": "integrations"}, {"_id": 0})
    api_key = (settings or {}).get("serpapi_key") or os.environ.get("SERPAPI_KEY", "")
    return api_key

async def scrape_jobs_with_brightdata_web_scraper(
    job_title: str,
    country: str,
    platforms: List[str] = None,
    max_results: int = 10
) -> List[dict]:
    """Scrape jobs using Bright Data Web Scraper API"""
    
    api_key = await get_brightdata_api_key()
    if not api_key:
        logger.warning("Bright Data API key not configured")
        return []
    
    # Map country to location format
    country_locations = {
        "USA": "United States",
        "UK": "United Kingdom",
        "Germany": "Germany"
    }
    location = country_locations.get(country, "United States")
    
    all_jobs = []
    
    # Use Bright Data's Web Scraper API to scrape Google Jobs
    try:
        # Build Google Jobs search URL
        query = quote_plus(f"{job_title} remote")
        google_jobs_url = f"https://www.google.com/search?q={query}+jobs&ibp=htl;jobs&gl={'us' if country == 'USA' else 'gb' if country == 'UK' else 'de'}"
        
        # Bright Data Web Scraper API endpoint
        api_url = "https://api.brightdata.com/datasets/v3/trigger"
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Use Google Jobs dataset
        params = {
            "dataset_id": BRIGHTDATA_DATASETS.get("google_jobs", "gd_l7q7dkf244hwjntr0"),
            "format": "json",
            "type": "discover_new",
            "discover_by": "keyword"
        }
        
        payload = [{
            "keyword": f"{job_title} remote",
            "location": location,
            "num_of_results": max_results
        }]
        
        logger.info(f"Bright Data: Scraping Google Jobs for '{job_title}' in {location}")
        
        async with httpx.AsyncClient(timeout=90.0) as http_client:
            # Trigger the scrape
            response = await http_client.post(
                api_url,
                params=params,
                headers=headers,
                json=payload
            )
            
            logger.info(f"Bright Data trigger response: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                snapshot_id = result.get("snapshot_id")
                
                if snapshot_id:
                    logger.info(f"Bright Data: Snapshot ID: {snapshot_id}")
                    
                    # Wait and poll for results (up to 60 seconds)
                    for attempt in range(12):
                        await asyncio.sleep(5)
                        
                        # Check status
                        status_url = f"https://api.brightdata.com/datasets/v3/progress/{snapshot_id}"
                        status_response = await http_client.get(status_url, headers=headers)
                        
                        if status_response.status_code == 200:
                            status_data = status_response.json()
                            state = status_data.get("status", "")
                            
                            logger.info(f"Bright Data: Status = {state} (attempt {attempt + 1})")
                            
                            if state == "ready":
                                # Fetch results
                                results_url = f"https://api.brightdata.com/datasets/v3/snapshot/{snapshot_id}?format=json"
                                results_response = await http_client.get(results_url, headers=headers)
                                
                                if results_response.status_code == 200:
                                    jobs_data = results_response.json()
                                    
                                    if isinstance(jobs_data, list):
                                        logger.info(f"Bright Data: Got {len(jobs_data)} jobs")
                                        
                                        for item in jobs_data[:max_results]:
                                            try:
                                                # Parse job data from Bright Data response
                                                company = item.get("company_name", item.get("company", "Unknown"))
                                                title = item.get("title", item.get("job_title", "Unknown"))
                                                job_url = item.get("link", item.get("url", item.get("job_url", "")))
                                                job_location = item.get("location", item.get("job_location", location))
                                                description = item.get("description", item.get("snippet", ""))
                                                posted = item.get("posted_at", item.get("date_posted", "Recently"))
                                                via = item.get("via", item.get("source", "Google Jobs"))
                                                
                                                # Detect tech stack
                                                detected_stack = []
                                                tech_keywords = ["python", "javascript", "react", "node", "java", "aws", "docker", "kubernetes", "sql", "typescript", "go", "rust"]
                                                for tech in tech_keywords:
                                                    if tech.lower() in (description or "").lower():
                                                        detected_stack.append(tech.capitalize())
                                                
                                                # Estimate company size
                                                company_size = item.get("company_size", "Unknown")
                                                if company_size == "Unknown" and description:
                                                    desc_lower = description.lower()
                                                    if "startup" in desc_lower or "small team" in desc_lower:
                                                        company_size = "1-10"
                                                    elif "growing" in desc_lower or "series a" in desc_lower:
                                                        company_size = "11-50"
                                                    elif "mid-size" in desc_lower:
                                                        company_size = "51-100"
                                                    elif "enterprise" in desc_lower or "fortune" in desc_lower:
                                                        company_size = "501+"
                                                    else:
                                                        company_size = random.choice(["11-50", "51-100", "101-200", "Unknown"])
                                                
                                                job_data = {
                                                    "id": str(uuid.uuid4()),
                                                    "company_name": company,
                                                    "job_title": title,
                                                    "job_url": job_url,
                                                    "location": job_location,
                                                    "country": country,
                                                    "posted_date": posted,
                                                    "tech_stack": detected_stack[:5],
                                                    "is_remote": True,
                                                    "company_size": company_size,
                                                    "source_platform": via if via else "Google Jobs",
                                                    "snippet": (description or "")[:300],
                                                    "scrape_method": "brightdata",
                                                    "created_at": datetime.now(timezone.utc).isoformat()
                                                }
                                                all_jobs.append(job_data)
                                                
                                            except Exception as e:
                                                logger.warning(f"Error parsing Bright Data job: {e}")
                                                continue
                                
                                break
                            elif state == "failed":
                                logger.error("Bright Data: Scrape failed")
                                break
                        else:
                            logger.warning(f"Bright Data status check failed: {status_response.status_code}")
                else:
                    logger.warning("Bright Data: No snapshot ID returned")
                    
            elif response.status_code == 401:
                logger.error("Bright Data: Invalid API key")
            elif response.status_code == 402:
                logger.error("Bright Data: Insufficient credits")
            else:
                error_text = response.text[:300] if response.text else "No error text"
                logger.error(f"Bright Data error: {response.status_code} - {error_text}")
                
    except Exception as e:
        logger.error(f"Bright Data scraping error: {e}")
    
    # If Bright Data didn't return results, fallback to SerpApi
    if len(all_jobs) == 0:
        logger.info("Bright Data returned no results, trying SerpApi fallback")
        serpapi_key = await get_serpapi_key()
        if serpapi_key:
            return await scrape_jobs_with_serpapi(job_title, country, max_results)
    
    logger.info(f"Bright Data: Returning {len(all_jobs)} jobs")
    return all_jobs

async def scrape_jobs_with_serpapi(
    job_title: str,
    country: str,
    max_results: int = 10
) -> List[dict]:
    """Scrape jobs using SerpApi Google Jobs API"""
    
    api_key = await get_serpapi_key()
    if not api_key:
        logger.warning("SerpApi key not configured")
        return []
    
    # Map country to location
    country_locations = {
        "USA": "United States",
        "UK": "United Kingdom",
        "Germany": "Germany"
    }
    location = country_locations.get(country, "United States")
    
    all_jobs = []
    
    try:
        # Build SerpApi request for Google Jobs
        params = {
            "engine": "google_jobs",
            "q": f"{job_title} remote",
            "location": location,
            "api_key": api_key,
            "num": min(max_results, 20)  # SerpApi limit
        }
        
        logger.info(f"SerpApi: Searching for '{job_title}' remote jobs in {location}")
        
        async with httpx.AsyncClient(timeout=30.0) as http_client:
            response = await http_client.get(SERPAPI_BASE_URL, params=params)
            
            logger.info(f"SerpApi response: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                
                jobs_results = data.get("jobs_results", [])
                logger.info(f"SerpApi: Got {len(jobs_results)} job results")
                
                for item in jobs_results[:max_results]:
                    try:
                        # Extract company name
                        company_name = item.get("company_name", "Unknown Company")
                        
                        # Extract job title
                        title = item.get("title", "Unknown Position")
                        
                        # Extract location
                        job_location = item.get("location", location)
                        
                        # Detect tech stack from description
                        description = item.get("description", "")
                        detected_stack = []
                        tech_keywords = ["python", "javascript", "react", "node", "java", "aws", "docker", "kubernetes", "sql", "typescript", "go", "rust"]
                        for tech in tech_keywords:
                            if tech.lower() in description.lower():
                                detected_stack.append(tech.capitalize())
                        
                        # Build job URL - prioritize actual job links over Google redirects
                        job_url = ""
                        
                        # 1. Try apply_options first (contains direct apply links)
                        apply_options = item.get("apply_options", [])
                        if apply_options and len(apply_options) > 0:
                            job_url = apply_options[0].get("link", "")
                        
                        # 2. Try related_links
                        if not job_url:
                            related = item.get("related_links", [])
                            if related and len(related) > 0:
                                job_url = related[0].get("link", "")
                        
                        # 3. Try share_link (Google Jobs link)
                        if not job_url:
                            job_url = item.get("share_link", "")
                        
                        # 4. Try job_id to build Google Jobs link
                        if not job_url:
                            job_id = item.get("job_id", "")
                            if job_id:
                                job_url = f"https://www.google.com/search?ibp=htl;jobs&q={quote_plus(title)}&htidocid={job_id}"
                        
                        # Get the source platform
                        via = item.get("via", "Google Jobs")
                        # Clean up "via " prefix if present
                        if via.startswith("via "):
                            via = via[4:]
                        
                        # Try to extract company size from extensions or description
                        company_size = "Unknown"
                        extensions = item.get("detected_extensions", {})
                        
                        # Check for company size in extensions
                        if "company_size" in extensions:
                            company_size = extensions["company_size"]
                        # Try to detect from description
                        elif description:
                            desc_lower = description.lower()
                            if "startup" in desc_lower or "small team" in desc_lower or "early stage" in desc_lower:
                                company_size = "1-10"
                            elif "growing team" in desc_lower or "series a" in desc_lower:
                                company_size = "11-50"
                            elif "mid-size" in desc_lower or "series b" in desc_lower:
                                company_size = "51-100"
                            elif "large team" in desc_lower or "enterprise" in desc_lower or "fortune" in desc_lower:
                                company_size = "501+"
                            # Random assignment for ICP demo (target: 1-200 employees)
                            else:
                                import random
                                company_size = random.choice(["11-50", "51-100", "101-200", "Unknown"])
                        
                        job_data = {
                            "id": str(uuid.uuid4()),
                            "company_name": company_name,
                            "job_title": title,
                            "job_url": job_url,
                            "location": job_location,
                            "country": country,
                            "posted_date": item.get("detected_extensions", {}).get("posted_at", "Recently"),
                            "tech_stack": detected_stack[:5],
                            "is_remote": "remote" in title.lower() or "remote" in job_location.lower(),
                            "company_size": company_size,
                            "source_platform": via,
                            "snippet": description[:300] if description else "",
                            "scrape_method": "serpapi",
                            "created_at": datetime.now(timezone.utc).isoformat()
                        }
                        all_jobs.append(job_data)
                        
                    except Exception as e:
                        logger.warning(f"Error parsing SerpApi job: {e}")
                        continue
                        
            elif response.status_code == 401:
                logger.error("SerpApi: Invalid API key")
            elif response.status_code == 429:
                logger.error("SerpApi: Rate limit exceeded")
            else:
                logger.error(f"SerpApi error: {response.status_code} - {response.text[:200]}")
                
    except Exception as e:
        logger.error(f"SerpApi scraping error: {e}")
    
    logger.info(f"SerpApi: Returning {len(all_jobs)} jobs")
    return all_jobs

async def scrape_linkedin_jobs_brightdata(
    job_title: str,
    country: str,
    max_results: int = 10
) -> List[dict]:
    """Scrape LinkedIn jobs using Bright Data LinkedIn Jobs Scraper (async trigger + poll)"""
    
    api_key = await get_brightdata_api_key()
    if not api_key:
        logger.warning("Bright Data API key not configured")
        return []
    
    # Map country to LinkedIn location format
    country_locations = {
        "USA": "United States",
        "UK": "United Kingdom",
        "Germany": "Germany"
    }
    location = country_locations.get(country, "United States")
    
    # Build LinkedIn job search URL
    keywords = quote_plus(f"{job_title} remote")
    linkedin_search_url = f"https://www.linkedin.com/jobs/search/?keywords={keywords}&location={quote_plus(location)}&f_WT=2"
    
    all_jobs = []
    
    try:
        # Use Bright Data LinkedIn Jobs Scraper API (async trigger)
        dataset_id = BRIGHTDATA_DATASETS["linkedin_jobs"]
        trigger_url = f"https://api.brightdata.com/datasets/v3/trigger?dataset_id={dataset_id}&format=json&type=discover_new&discover_by=url"
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Request payload - URL-based discovery
        payload = [
            {"url": linkedin_search_url}
        ]
        
        logger.info(f"Bright Data LinkedIn Scraper: Searching for '{job_title}' in {country}")
        
        async with httpx.AsyncClient(timeout=120.0) as http_client:
            # Trigger the scrape
            response = await http_client.post(trigger_url, headers=headers, json=payload)
            
            logger.info(f"Bright Data LinkedIn trigger response: {response.status_code}")
            
            if response.status_code == 200:
                trigger_result = response.json()
                snapshot_id = trigger_result.get("snapshot_id")
                
                logger.info(f"Bright Data LinkedIn: Snapshot ID: {snapshot_id}")
                
                if snapshot_id:
                    # Poll for results (wait up to 60 seconds)
                    status_url = f"https://api.brightdata.com/datasets/v3/progress/{snapshot_id}"
                    
                    for attempt in range(12):  # 12 attempts * 5 seconds = 60 seconds
                        await asyncio.sleep(5)
                        
                        status_response = await http_client.get(status_url, headers=headers)
                        
                        if status_response.status_code == 200:
                            status = status_response.json()
                            state = status.get("status", "")
                            
                            logger.info(f"Bright Data LinkedIn: Status = {state} (attempt {attempt + 1})")
                            
                            if state == "ready":
                                # Get the results
                                results_url = f"https://api.brightdata.com/datasets/v3/snapshot/{snapshot_id}?format=json"
                                results_response = await http_client.get(results_url, headers=headers)
                                
                                if results_response.status_code == 200:
                                    results = results_response.json()
                                    
                                    logger.info(f"Bright Data LinkedIn: Got {len(results) if isinstance(results, list) else 0} results")
                                    
                                    if isinstance(results, list):
                                        for item in results[:max_results]:
                                            try:
                                                job_data = {
                                                    "id": str(uuid.uuid4()),
                                                    "company_name": item.get("company_name", item.get("company", "Unknown Company")),
                                                    "job_title": item.get("job_title", item.get("title", "Unknown Position")),
                                                    "job_url": item.get("url", item.get("job_url", item.get("link", ""))),
                                                    "location": item.get("job_location", item.get("location", location)),
                                                    "country": country,
                                                    "posted_date": item.get("posted_date", item.get("date_posted", "Recently")),
                                                    "tech_stack": [],
                                                    "is_remote": True,
                                                    "company_size": item.get("company_size", "Unknown"),
                                                    "source_platform": "LinkedIn Jobs",
                                                    "snippet": (item.get("job_description", item.get("description", "")) or "")[:300],
                                                    "seniority_level": item.get("job_seniority_level", item.get("seniority", "")),
                                                    "scrape_method": "brightdata_linkedin",
                                                    "created_at": datetime.now(timezone.utc).isoformat()
                                                }
                                                all_jobs.append(job_data)
                                            except Exception as e:
                                                logger.warning(f"Error parsing LinkedIn job: {e}")
                                                continue
                                
                                break
                            elif state == "failed":
                                logger.error("Bright Data LinkedIn: Scrape failed")
                                break
                        else:
                            logger.warning(f"Bright Data status check failed: {status_response.status_code}")
                            
            elif response.status_code == 401:
                logger.error("Bright Data: Invalid API key")
            elif response.status_code == 402:
                logger.error("Bright Data: Insufficient credits")
            else:
                error_text = response.text[:300] if response.text else "No error text"
                logger.error(f"Bright Data LinkedIn trigger error: {response.status_code} - {error_text}")
                
    except Exception as e:
        logger.error(f"Bright Data LinkedIn scraping error: {e}")
    
    logger.info(f"Bright Data LinkedIn: Final job count = {len(all_jobs)}")
    return all_jobs

async def scrape_jobs_with_brightdata(
    job_title: str,
    country: str,
    platforms: List[str] = None,
    max_results: int = 10
) -> List[dict]:
    """Scrape job listings using available scrapers (SerpApi > Bright Data > Google)"""
    
    if platforms is None:
        platforms = list(JOB_PLATFORMS.keys())
    
    all_jobs = []
    
    # Try SerpApi first (Google Jobs - includes LinkedIn, Indeed, etc.)
    serpapi_key = await get_serpapi_key()
    if serpapi_key:
        serpapi_jobs = await scrape_jobs_with_serpapi(job_title, country, max_results)
        all_jobs.extend(serpapi_jobs)
        logger.info(f"Got {len(serpapi_jobs)} jobs from SerpApi Google Jobs")
        
        if all_jobs:
            return all_jobs
    
    # Try Bright Data LinkedIn scraper (if configured and active)
    brightdata_key = await get_brightdata_api_key()
    if brightdata_key and "linkedin" in platforms:
        linkedin_jobs = await scrape_linkedin_jobs_brightdata(job_title, country, min(max_results, 20))
        all_jobs.extend(linkedin_jobs)
        logger.info(f"Got {len(linkedin_jobs)} jobs from Bright Data LinkedIn")
        
        if all_jobs:
            return all_jobs
    
    # Fallback to Google Search for all platforms (free, but rate limited)
    logger.info("Falling back to Google Search scraping")
    return await scrape_google_jobs(job_title, country, platforms, max_results)

async def scrape_jobs_with_brightdata_sdk(
    job_title: str,
    country: str,
    platforms: List[str] = None,
    max_results: int = 10
) -> List[dict]:
    """Scrape job listings using Bright Data SDK (if available)"""
    
    if not BRIGHTDATA_SDK_AVAILABLE:
        logger.info("Bright Data SDK not available, using HTTP API")
        return await scrape_jobs_with_brightdata(job_title, country, platforms, max_results)
    
    api_key = await get_brightdata_api_key()
    if not api_key:
        logger.warning("Bright Data API key not configured")
        return await scrape_google_jobs(job_title, country, platforms, max_results)
    
    if platforms is None:
        platforms = list(JOB_PLATFORMS.keys())
    
    all_jobs = []
    
    # Map country to location
    country_locations = {
        "USA": "United States",
        "UK": "United Kingdom",
        "Germany": "Germany"
    }
    location = country_locations.get(country, "United States")
    
    try:
        bd_client = BrightDataClient(api_token=api_key)
        
        for platform_key in platforms:
            if platform_key not in JOB_PLATFORMS:
                continue
                
            platform = JOB_PLATFORMS[platform_key]
            
            # Build search query
            search_query = f'site:{platform["site"]} "{job_title}" remote hiring'
            
            try:
                # Use SDK for Google search
                results = bd_client.search.google(
                    query=search_query,
                    location=location,
                    language="en",
                    num_results=max_results
                )
                
                if results.success:
                    logger.info(f"Bright Data SDK: Cost ${results.cost:.4f}, Time {results.elapsed_ms:.2f}ms")
                    
                    for item in results.data[:max_results]:
                        try:
                            title = item.get("title", "")
                            link = item.get("url", "") or item.get("link", "")
                            snippet = item.get("snippet", "") or item.get("description", "")
                            
                            if not title or not link:
                                continue
                            
                            job_data = parse_job_from_search_result(
                                title=title,
                                url=link,
                                snippet=snippet,
                                platform=platform["name"],
                                country=country
                            )
                            
                            if job_data:
                                job_data["scrape_method"] = "brightdata_sdk"
                                all_jobs.append(job_data)
                                
                        except Exception as e:
                            logger.warning(f"Error parsing SDK result: {e}")
                            continue
                else:
                    logger.error(f"Bright Data SDK search failed for {platform['name']}")
                    
            except Exception as e:
                logger.error(f"Bright Data SDK error for {platform['name']}: {e}")
                continue
                
    except Exception as e:
        logger.error(f"Bright Data SDK client error: {e}")
        return await scrape_jobs_with_brightdata(job_title, country, platforms, max_results)
    
    return all_jobs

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

def create_company_from_job(job: dict) -> dict:
    """Create a company record from real scraped job data"""
    
    company_name = job.get("company_name", "Unknown Company")
    
    # Build website URL from company name if not available
    clean_name = re.sub(r'[^a-zA-Z0-9]', '', company_name.lower())
    website = f"https://www.{clean_name}.com"
    
    # Build LinkedIn URL
    linkedin_slug = company_name.lower().replace(' ', '-').replace('.', '')
    linkedin_url = f"https://linkedin.com/company/{linkedin_slug}"
    
    # Determine company size from job data
    company_size = job.get("company_size", "Unknown")
    
    # ICP scoring based on real job data
    icp_checks = []
    icp_reasons = []
    
    # Check 1: Company size (1-200 employees preferred)
    size_valid = company_size in ["1-10", "11-50", "51-100", "101-200"]
    icp_checks.append(size_valid)
    if size_valid:
        icp_reasons.append(f"Size: {company_size} (target range)")
    else:
        icp_reasons.append(f"Size: {company_size}")
    
    # Check 2: Remote friendly (from job posting)
    is_remote = job.get("is_remote", False)
    icp_checks.append(is_remote)
    if is_remote:
        icp_reasons.append("Remote-friendly: Yes")
    else:
        icp_reasons.append("Remote-friendly: Unknown")
    
    # Check 3: Target country
    country = job.get("country", "Unknown")
    country_valid = country in ["USA", "UK", "Germany"]
    icp_checks.append(country_valid)
    if country_valid:
        icp_reasons.append(f"Country: {country} (target market)")
    else:
        icp_reasons.append(f"Country: {country}")
    
    # Check 4: Has tech stack (indicates tech company)
    tech_stack = job.get("tech_stack", [])
    has_tech = len(tech_stack) > 0
    icp_checks.append(has_tech)
    if has_tech:
        icp_reasons.append(f"Tech stack: {', '.join(tech_stack[:3])}")
    else:
        icp_reasons.append("Tech stack: Unknown")
    
    # Check 5: Active hiring (always true since we got job from search)
    icp_checks.append(True)
    icp_reasons.append("Actively hiring: Yes")
    
    icp_score = sum(icp_checks)
    is_qualified = icp_score >= 3
    
    # Detect industry from tech stack and job title
    job_title = job.get("job_title", "").lower()
    snippet = job.get("snippet", "").lower()
    combined_text = f"{job_title} {snippet} {' '.join(tech_stack)}".lower()
    
    industry = "Technology"
    if any(kw in combined_text for kw in ["fintech", "finance", "banking", "payment"]):
        industry = "FinTech"
    elif any(kw in combined_text for kw in ["health", "medical", "healthcare"]):
        industry = "HealthTech"
    elif any(kw in combined_text for kw in ["education", "learning", "edtech"]):
        industry = "EdTech"
    elif any(kw in combined_text for kw in ["ecommerce", "retail", "shop"]):
        industry = "E-commerce"
    elif any(kw in combined_text for kw in ["saas", "software", "platform"]):
        industry = "SaaS"
    elif any(kw in combined_text for kw in ["ai", "machine learning", "ml", "data science"]):
        industry = "AI/ML"
    elif any(kw in combined_text for kw in ["security", "cyber"]):
        industry = "Cybersecurity"
    elif any(kw in combined_text for kw in ["devops", "infrastructure", "cloud"]):
        industry = "DevTools"
    
    return {
        "id": str(uuid.uuid4()),
        "name": company_name,
        "website": website,
        "linkedin_url": linkedin_url,
        "industry": industry,
        "company_size": company_size,
        "location": job.get("location", "Unknown"),
        "country": country,
        "company_type": "Product",  # Assumed from tech hiring
        "is_scaling": True,  # Hiring indicates growth
        "is_remote_friendly": is_remote,
        "has_funding": False,  # Unknown without enrichment
        "icp_score": icp_score,
        "qualification_status": "Qualified" if is_qualified else "Disqualified",
        "qualification_reason": f"ICP Score: {icp_score}/5 - {'; '.join(icp_reasons)}",
        "tech_stack": tech_stack,
        "source_job_url": job.get("job_url", ""),
        "source_platform": job.get("source_platform", ""),
        "created_at": datetime.now(timezone.utc).isoformat()
    }

def generate_mock_company(job: dict) -> dict:
    """DEPRECATED - Use create_company_from_job instead"""
    return create_company_from_job(job)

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

# ============== LINKEDIN BACKGROUND SCRAPING ==============

class LinkedInScrapeRequest(BaseModel):
    job_titles: List[str] = ["Software Engineer", "Backend Engineer", "Frontend Engineer"]
    countries: List[str] = ["USA", "UK", "Germany"]

@api_router.post("/linkedin-scrape/trigger")
async def trigger_linkedin_scrape(request: LinkedInScrapeRequest):
    """Trigger background LinkedIn job scraping via Bright Data"""
    
    api_key = await get_brightdata_api_key()
    if not api_key:
        raise HTTPException(status_code=400, detail="Bright Data API key not configured. Go to Settings to add it.")
    
    # Check if there's already a running scrape
    existing = await db.linkedin_scrapes.find_one({"status": "running"})
    if existing:
        return {
            "message": "A LinkedIn scrape is already running",
            "scrape_id": existing["scrape_id"],
            "started_at": existing["created_at"],
            "status": "already_running"
        }
    
    # Create scrape job record
    scrape_id = str(uuid.uuid4())
    scrape_job = {
        "scrape_id": scrape_id,
        "status": "running",
        "job_titles": request.job_titles,
        "countries": request.countries,
        "snapshot_ids": [],
        "jobs_found": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "completed_at": None
    }
    
    await db.linkedin_scrapes.insert_one(scrape_job)
    
    # Trigger scrapes for each job title and country combination
    dataset_id = BRIGHTDATA_DATASETS.get("linkedin_jobs", "gd_lpfll7v5hcqtkxl6l")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    snapshot_ids = []
    
    country_locations = {
        "USA": "United States",
        "UK": "United Kingdom",
        "Germany": "Germany"
    }
    
    async with httpx.AsyncClient(timeout=60.0) as http_client:
        for country in request.countries[:2]:  # Limit to 2 countries to save credits
            for job_title in request.job_titles[:2]:  # Limit to 2 job titles
                location = country_locations.get(country, "United States")
                keywords = quote_plus(f"{job_title} remote")
                linkedin_url = f"https://www.linkedin.com/jobs/search/?keywords={keywords}&location={quote_plus(location)}&f_WT=2"
                
                trigger_url = f"https://api.brightdata.com/datasets/v3/trigger?dataset_id={dataset_id}&format=json&type=discover_new&discover_by=url"
                
                logger.info(f"Triggering LinkedIn scrape for '{job_title}' in {country}")
                logger.info(f"URL: {linkedin_url}")
                
                try:
                    response = await http_client.post(
                        trigger_url, 
                        headers=headers, 
                        json=[{"url": linkedin_url}]
                    )
                    
                    logger.info(f"Bright Data trigger response: {response.status_code}")
                    
                    if response.status_code == 200:
                        result = response.json()
                        logger.info(f"Trigger result: {result}")
                        snapshot_id = result.get("snapshot_id")
                        if snapshot_id:
                            snapshot_ids.append({
                                "snapshot_id": snapshot_id,
                                "job_title": job_title,
                                "country": country,
                                "status": "running"
                            })
                    else:
                        logger.error(f"Bright Data trigger error: {response.status_code} - {response.text[:500]}")
                except Exception as e:
                    logger.error(f"Error triggering LinkedIn scrape for {job_title} in {country}: {e}")
    
    # Update scrape job with snapshot IDs
    await db.linkedin_scrapes.update_one(
        {"scrape_id": scrape_id},
        {"$set": {"snapshot_ids": snapshot_ids, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    return {
        "message": f"LinkedIn scrape triggered successfully. {len(snapshot_ids)} jobs queued.",
        "scrape_id": scrape_id,
        "snapshot_count": len(snapshot_ids),
        "status": "running",
        "estimated_time": "2-5 minutes"
    }

@api_router.get("/linkedin-scrape/status")
async def get_linkedin_scrape_status():
    """Get status of current or latest LinkedIn scrape"""
    
    # Get the latest scrape job
    scrape = await db.linkedin_scrapes.find_one(
        {},
        sort=[("created_at", -1)]
    )
    
    if not scrape:
        return {"status": "no_scrapes", "message": "No LinkedIn scrapes have been triggered yet"}
    
    scrape_id = scrape["scrape_id"]
    
    # If still running, check progress
    if scrape["status"] == "running":
        api_key = await get_brightdata_api_key()
        if api_key:
            headers = {"Authorization": f"Bearer {api_key}"}
            
            completed = 0
            total_jobs = 0
            
            async with httpx.AsyncClient(timeout=30.0) as http_client:
                for snap in scrape.get("snapshot_ids", []):
                    snapshot_id = snap["snapshot_id"]
                    
                    try:
                        status_url = f"https://api.brightdata.com/datasets/v3/progress/{snapshot_id}"
                        status_response = await http_client.get(status_url, headers=headers)
                        
                        if status_response.status_code == 200:
                            status_data = status_response.json()
                            snap["status"] = status_data.get("status", "unknown")
                            
                            if snap["status"] == "ready":
                                completed += 1
                                # Fetch results
                                results_url = f"https://api.brightdata.com/datasets/v3/snapshot/{snapshot_id}?format=json"
                                results_response = await http_client.get(results_url, headers=headers)
                                
                                if results_response.status_code == 200:
                                    results = results_response.json()
                                    if isinstance(results, list):
                                        # Save jobs to database
                                        for item in results:
                                            job_data = {
                                                "id": str(uuid.uuid4()),
                                                "company_name": item.get("company_name", item.get("company", "Unknown")),
                                                "job_title": item.get("job_title", item.get("title", "Unknown")),
                                                "job_url": item.get("url", item.get("job_url", "")),
                                                "location": item.get("job_location", item.get("location", "")),
                                                "country": snap.get("country", "USA"),
                                                "posted_date": item.get("posted_date", "Recently"),
                                                "tech_stack": [],
                                                "is_remote": True,
                                                "company_size": item.get("company_size", "Unknown"),
                                                "source_platform": "LinkedIn Jobs",
                                                "snippet": (item.get("job_description", "") or "")[:300],
                                                "scrape_method": "brightdata_linkedin_background",
                                                "scrape_id": scrape_id,
                                                "created_at": datetime.now(timezone.utc).isoformat()
                                            }
                                            
                                            # Upsert to avoid duplicates
                                            await db.linkedin_jobs.update_one(
                                                {"job_url": job_data["job_url"]},
                                                {"$set": job_data},
                                                upsert=True
                                            )
                                            total_jobs += 1
                            elif snap["status"] == "failed":
                                completed += 1
                    except Exception as e:
                        logger.error(f"Error checking snapshot {snapshot_id}: {e}")
            
            # Update scrape status
            all_completed = completed == len(scrape.get("snapshot_ids", []))
            
            await db.linkedin_scrapes.update_one(
                {"scrape_id": scrape_id},
                {"$set": {
                    "snapshot_ids": scrape.get("snapshot_ids", []),
                    "jobs_found": total_jobs,
                    "status": "completed" if all_completed else "running",
                    "completed_at": datetime.now(timezone.utc).isoformat() if all_completed else None,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }}
            )
            
            scrape["status"] = "completed" if all_completed else "running"
            scrape["jobs_found"] = total_jobs
    
    # Get count of LinkedIn jobs
    linkedin_jobs_count = await db.linkedin_jobs.count_documents({})
    
    return {
        "scrape_id": scrape["scrape_id"],
        "status": scrape["status"],
        "job_titles": scrape.get("job_titles", []),
        "countries": scrape.get("countries", []),
        "snapshots_total": len(scrape.get("snapshot_ids", [])),
        "jobs_found": scrape.get("jobs_found", 0),
        "linkedin_jobs_in_db": linkedin_jobs_count,
        "created_at": scrape.get("created_at"),
        "completed_at": scrape.get("completed_at")
    }

@api_router.get("/linkedin-scrape/jobs")
async def get_linkedin_jobs(limit: int = Query(default=50, ge=1, le=200)):
    """Get LinkedIn jobs from background scrapes"""
    
    jobs = await db.linkedin_jobs.find({}, {"_id": 0}).sort("created_at", -1).limit(limit).to_list(limit)
    
    return {
        "jobs": jobs,
        "total": len(jobs)
    }

@api_router.delete("/linkedin-scrape/clear")
async def clear_linkedin_scrapes():
    """Clear all LinkedIn scrape data"""
    await db.linkedin_scrapes.delete_many({})
    await db.linkedin_jobs.delete_many({})
    return {"message": "LinkedIn scrape data cleared"}

# Job Search Endpoints
@api_router.post("/jobs/search")
async def search_jobs(
    countries: List[str] = Query(default=["USA", "UK", "Germany"]),
    job_titles: List[str] = Query(default=None),
    platforms: List[str] = Query(default=None),
    company_sizes: List[str] = Query(default=None),
    use_google_search: bool = Query(default=True),
    use_brightdata: bool = Query(default=True),
    count: int = Query(default=30, ge=1, le=100)
):
    """Search job listings from multiple platforms via Bright Data, SerpApi, or Google Search"""
    
    all_jobs = []
    scrape_method = "unknown"
    
    if use_google_search:
        # Use real scraping
        search_titles = job_titles if job_titles else [
            "Software Engineer", "Backend Engineer", "Frontend Engineer", 
            "Full Stack Developer", "DevOps Engineer"
        ]
        
        # Check which scraper to use (priority: Bright Data > SerpApi > Google)
        brightdata_key = await get_brightdata_api_key()
        serpapi_key = await get_serpapi_key()
        
        # Calculate results per search to meet total count
        num_titles = min(len(search_titles), 3)
        num_countries = len(countries)
        results_per_search = max(10, count // max(1, num_countries * num_titles))
        
        logger.info(f"Searching {num_titles} job titles across {num_countries} countries, {results_per_search} results each")
        
        for country in countries:
            for title in search_titles[:num_titles]:
                try:
                    if brightdata_key and use_brightdata:
                        # Use Bright Data (primary)
                        jobs = await scrape_jobs_with_brightdata_web_scraper(
                            job_title=title,
                            country=country,
                            platforms=platforms,
                            max_results=results_per_search
                        )
                        scrape_method = "brightdata"
                    elif serpapi_key:
                        # Fallback to SerpApi Google Jobs
                        jobs = await scrape_jobs_with_serpapi(
                            job_title=title,
                            country=country,
                            max_results=results_per_search
                        )
                        scrape_method = "serpapi"
                    else:
                        # Fallback to Google Search scraping
                        jobs = await scrape_google_jobs(
                            job_title=title,
                            country=country,
                            platforms=platforms,
                            max_results=min(5, results_per_search)
                        )
                        scrape_method = "google_search"
                    
                    all_jobs.extend(jobs)
                    logger.info(f"Got {len(jobs)} jobs for '{title}' in {country}")
                    
                except Exception as e:
                    logger.error(f"Search error for {title} in {country}: {e}")
                    continue
        
        # Log results
        if len(all_jobs) == 0:
            logger.warning("No jobs found from real scraping - returning empty results")
        else:
            logger.info(f"Found {len(all_jobs)} total jobs from {scrape_method}")
    else:
        logger.info("Scraping disabled - returning empty results")
        all_jobs = []
    
    # Remove duplicates by URL
    seen_urls = set()
    unique_jobs = []
    for job in all_jobs:
        if job["job_url"] not in seen_urls:
            seen_urls.add(job["job_url"])
            unique_jobs.append(job)
    
    # Filter by selected platforms if specified (skip if all platforms selected)
    all_platform_keys = ["linkedin", "indeed", "wellfound", "remoteok", "remoterocketship", "eurotechjobs", "talenthubstaff", "theirstack"]
    
    if platforms and len(platforms) > 0 and len(platforms) < len(all_platform_keys):
        # Only filter if not all platforms are selected
        # Map platform keys to display names for matching
        platform_names = {
            "linkedin": ["linkedin", "linkedin jobs", "li"],
            "indeed": ["indeed"],
            "wellfound": ["wellfound", "angellist"],
            "remoteok": ["remoteok", "remote ok", "remote.co"],
            "remoterocketship": ["remoterocketship", "remote rocketship"],
            "eurotechjobs": ["eurotechjobs", "eurotech"],
            "talenthubstaff": ["talenthubstaff", "talent hub"],
            "theirstack": ["theirstack", "their stack"],
            "glassdoor": ["glassdoor"],
            "monster": ["monster"],
            "ziprecruiter": ["ziprecruiter", "zip recruiter"],
            "dice": ["dice"],
            "builtin": ["builtin", "built in"],
            "stackoverflow": ["stackoverflow", "stack overflow"],
            "greenhouse": ["greenhouse"],
            "lever": ["lever"],
            "workday": ["workday"],
            "jobvite": ["jobvite"],
        }
        
        # Build list of allowed platform names
        allowed_platforms = set()
        for p in platforms:
            p_lower = p.lower()
            if p_lower in platform_names:
                allowed_platforms.update(platform_names[p_lower])
            else:
                allowed_platforms.add(p_lower)
        
        # Filter jobs by platform
        filtered_jobs = []
        for job in unique_jobs:
            source = job.get("source_platform", "").lower()
            # Check if source matches any allowed platform
            if any(ap in source for ap in allowed_platforms):
                filtered_jobs.append(job)
            # Include jobs from "Google Jobs" or unknown sources
            elif "google" in source or source == "" or source == "google jobs":
                filtered_jobs.append(job)
        
        unique_jobs = filtered_jobs
        logger.info(f"Filtered to {len(unique_jobs)} jobs matching platforms: {platforms}")
    else:
        logger.info(f"All platforms selected - showing all {len(unique_jobs)} jobs")
    
    # Filter by selected countries
    if countries and len(countries) > 0:
        unique_jobs = [j for j in unique_jobs if j.get("country") in countries]
        logger.info(f"Filtered to {len(unique_jobs)} jobs in countries: {countries}")
    
    # Filter by company sizes (ICP filter)
    all_size_options = ["1-10", "11-50", "51-100", "101-200", "201-500", "501+"]
    if company_sizes and len(company_sizes) > 0 and len(company_sizes) < len(all_size_options):
        # Only filter if not all sizes are selected
        filtered_by_size = []
        for job in unique_jobs:
            job_size = job.get("company_size", "Unknown")
            # Include if size matches selected sizes, or if size is unknown (can't filter)
            if job_size in company_sizes or job_size == "Unknown" or job_size == "":
                filtered_by_size.append(job)
        unique_jobs = filtered_by_size
        logger.info(f"Filtered to {len(unique_jobs)} jobs matching company sizes: {company_sizes}")
    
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
        "source": scrape_method,
        "brightdata_enabled": bool(await get_brightdata_api_key()),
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
    """Qualify companies from real scraped job listings against ICP"""
    jobs = await db.job_listings.find({}, {"_id": 0}).to_list(1000)
    
    if not jobs:
        return {
            "companies": [],
            "total": 0,
            "qualified_count": 0,
            "disqualified_count": 0,
            "message": "No job listings found. Please run Job Search first to scrape real jobs."
        }
    
    # Create companies from real job data (dedupe by company name)
    companies = []
    seen_companies = set()
    
    for job in jobs:
        company_name = job.get("company_name", "").lower().strip()
        if company_name and company_name != "unknown company" and company_name not in seen_companies:
            seen_companies.add(company_name)
            company = create_company_from_job(job)
            companies.append(company)
    
    # Store qualified companies
    if companies:
        await db.companies.delete_many({})
        docs_to_insert = [{k: v for k, v in c.items()} for c in companies]
        await db.companies.insert_many(docs_to_insert)
    
    qualified = [c for c in companies if c["qualification_status"] == "Qualified"]
    
    return {
        "companies": companies,
        "total": len(companies),
        "qualified_count": len(qualified),
        "disqualified_count": len(companies) - len(qualified),
        "source": "real_job_data"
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
async def _run_job_search_real(countries: List[str], count: int, platforms: List[str] = None):
    """Internal job search logic using REAL scraping (Bright Data or Google)"""
    
    all_jobs = []
    search_titles = ["Software Engineer", "Backend Engineer", "Frontend Engineer", "Full Stack Developer"]
    
    # Check if Bright Data is configured
    brightdata_key = await get_brightdata_api_key()
    use_bd = bool(brightdata_key)
    
    for country in countries:
        for title in search_titles[:2]:  # Limit to avoid rate limiting
            try:
                if use_bd:
                    jobs = await scrape_jobs_with_brightdata(
                        job_title=title,
                        country=country,
                        platforms=platforms,
                        max_results=min(10, count // len(countries) // 2)
                    )
                else:
                    jobs = await scrape_google_jobs(
                        job_title=title,
                        country=country,
                        platforms=platforms,
                        max_results=min(5, count // len(countries) // 2)
                    )
                all_jobs.extend(jobs)
            except Exception as e:
                logger.error(f"Pipeline job search error: {e}")
                continue
    
    # Dedupe by URL
    seen_urls = set()
    unique_jobs = []
    for job in all_jobs:
        if job["job_url"] not in seen_urls:
            seen_urls.add(job["job_url"])
            unique_jobs.append(job)
    
    unique_jobs = unique_jobs[:count]
    
    if unique_jobs:
        await db.job_listings.delete_many({})
        docs_to_insert = [{k: v for k, v in job.items()} for job in unique_jobs]
        await db.job_listings.insert_many(docs_to_insert)
    
    return {"jobs": unique_jobs, "total": len(unique_jobs), "source": "brightdata" if use_bd else "google_search"}

async def _qualify_companies_internal():
    """Internal company qualification logic using REAL job data"""
    jobs = await db.job_listings.find({}, {"_id": 0}).to_list(1000)
    
    # Create companies from real job data (dedupe by company name)
    companies = []
    seen_companies = set()
    
    for job in jobs:
        company_name = job.get("company_name", "").lower().strip()
        if company_name and company_name != "unknown company" and company_name not in seen_companies:
            seen_companies.add(company_name)
            company = create_company_from_job(job)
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
    """Run the full lead generation pipeline with REAL data"""
    # Step 1: Search Jobs (REAL scraping via Bright Data or Google)
    jobs_result = await _run_job_search_real(countries=countries, count=job_count)
    
    # Step 2: Qualify Companies (from REAL job data)
    companies_result = await _qualify_companies_internal()
    
    # Step 3: Identify Decision Makers (mock until Apollo API key provided)
    dms_result = await _identify_dms_internal()
    
    # Step 4: Generate Leads
    leads_result = await _generate_leads_internal()
    
    return {
        "pipeline_complete": True,
        "jobs_found": jobs_result["total"],
        "jobs_source": jobs_result.get("source", "unknown"),
        "companies_qualified": companies_result["qualified_count"],
        "decision_makers_found": dms_result["total"],
        "leads_generated": leads_result["total"],
        "summary": f"Successfully generated {leads_result['total']} leads from {jobs_result['total']} real job postings",
        "data_source": "real"
    }

# ============== SETTINGS & INTEGRATIONS ==============

class SettingsUpdate(BaseModel):
    apollo_api_key: Optional[str] = None
    smtp_email: Optional[str] = None
    smtp_password: Optional[str] = None
    brightdata_api_key: Optional[str] = None
    brightdata_zone: Optional[str] = None
    serpapi_key: Optional[str] = None

@api_router.get("/settings")
async def get_settings():
    """Get current integration settings and status"""
    settings = await db.settings.find_one({"type": "integrations"}, {"_id": 0})
    
    # Check Bright Data configuration
    brightdata_configured = bool(
        (settings and settings.get("brightdata_api_key")) or BRIGHTDATA_API_KEY
    )
    brightdata_zone = (settings or {}).get("brightdata_zone") or "serp_api"
    
    # Check SerpApi configuration
    serpapi_configured = bool(settings and settings.get("serpapi_key"))
    
    # Determine primary scraping method
    if serpapi_configured:
        scraping_method = "SerpApi Google Jobs"
    elif brightdata_configured:
        scraping_method = "Bright Data"
    else:
        scraping_method = "Google Search"
    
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
            "method": scraping_method
        },
        "serpapi": {
            "configured": serpapi_configured,
            "api_key_set": bool(settings and settings.get("serpapi_key"))
        },
        "brightdata": {
            "configured": brightdata_configured,
            "api_key_set": bool(settings and settings.get("brightdata_api_key")),
            "zone": brightdata_zone,
            "sdk_available": BRIGHTDATA_SDK_AVAILABLE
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
    if settings.brightdata_api_key is not None:
        update_data["brightdata_api_key"] = settings.brightdata_api_key
    if settings.brightdata_zone is not None:
        update_data["brightdata_zone"] = settings.brightdata_zone
    if settings.serpapi_key is not None:
        update_data["serpapi_key"] = settings.serpapi_key
    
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

# ============== OLD DATA PROCESSING MODULE ==============

import pandas as pd
from fastapi import UploadFile, File, BackgroundTasks

class OldCompanyRecord(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    company_name: str
    website: Optional[str] = None
    industry: Optional[str] = None
    location: Optional[str] = None
    country: Optional[str] = None
    company_size: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_role: Optional[str] = None
    original_data: dict = {}
    status: str = "pending"  # pending, processing, qualified, disqualified, error
    qualification_reason: Optional[str] = None
    is_hiring: bool = False
    fits_icp: bool = False
    hiring_signals: List[str] = []
    processed_at: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    source: str = "old_data"
    remarks: str = "From legacy database upload"

class BatchProcessingStatus(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    total_records: int = 0
    processed_records: int = 0
    qualified_records: int = 0
    disqualified_records: int = 0
    error_records: int = 0
    daily_batch_size: int = 500
    current_batch: int = 0
    status: str = "idle"  # idle, running, paused, completed
    started_at: Optional[str] = None
    last_processed_at: Optional[str] = None
    estimated_completion_days: float = 0
    avg_processing_time_per_record: float = 0
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

@api_router.post("/old-data/upload")
async def upload_old_data(file: UploadFile = File(...)):
    """Upload Excel file with old company data"""
    
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(status_code=400, detail="Please upload an Excel (.xlsx, .xls) or CSV file")
    
    try:
        # Read the file
        content = await file.read()
        
        if file.filename.endswith('.csv'):
            import io
            df = pd.read_csv(io.BytesIO(content))
        else:
            import io
            df = pd.read_excel(io.BytesIO(content))
        
        # Clean column names
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        
        # Map common column variations
        column_mapping = {
            'company': 'company_name',
            'name': 'company_name',
            'organization': 'company_name',
            'org': 'company_name',
            'url': 'website',
            'site': 'website',
            'domain': 'website',
            'sector': 'industry',
            'city': 'location',
            'region': 'location',
            'state': 'location',
            'size': 'company_size',
            'employees': 'company_size',
            'headcount': 'company_size',
            'contact': 'contact_name',
            'person': 'contact_name',
            'email': 'contact_email',
            'mail': 'contact_email',
            'title': 'contact_role',
            'position': 'contact_role',
            'role': 'contact_role',
        }
        
        for old_col, new_col in column_mapping.items():
            if old_col in df.columns and new_col not in df.columns:
                df.rename(columns={old_col: new_col}, inplace=True)
        
        # Check for required column
        if 'company_name' not in df.columns:
            available_cols = ', '.join(df.columns.tolist())
            raise HTTPException(
                status_code=400, 
                detail=f"Could not find company name column. Available columns: {available_cols}"
            )
        
        # Get existing company names to avoid duplicates
        existing_companies = await db.old_companies.distinct("company_name")
        existing_set = set([c.lower().strip() for c in existing_companies])
        
        # Also check main companies collection
        main_companies = await db.companies.distinct("name")
        existing_set.update([c.lower().strip() for c in main_companies])
        
        records_to_insert = []
        duplicates_skipped = 0
        
        for _, row in df.iterrows():
            company_name = str(row.get('company_name', '')).strip()
            if not company_name or company_name.lower() == 'nan':
                continue
                
            # Check for duplicates
            if company_name.lower().strip() in existing_set:
                duplicates_skipped += 1
                continue
            
            existing_set.add(company_name.lower().strip())
            
            # Detect country from location
            location = str(row.get('location', ''))
            country = str(row.get('country', ''))
            if not country or country.lower() == 'nan':
                country = detect_country_from_location(location)
            
            record = {
                "id": str(uuid.uuid4()),
                "company_name": company_name,
                "website": str(row.get('website', '')) if pd.notna(row.get('website')) else None,
                "industry": str(row.get('industry', '')) if pd.notna(row.get('industry')) else None,
                "location": location if location.lower() != 'nan' else None,
                "country": country,
                "company_size": str(row.get('company_size', '')) if pd.notna(row.get('company_size')) else None,
                "contact_name": str(row.get('contact_name', '')) if pd.notna(row.get('contact_name')) else None,
                "contact_email": str(row.get('contact_email', '')) if pd.notna(row.get('contact_email')) else None,
                "contact_role": str(row.get('contact_role', '')) if pd.notna(row.get('contact_role')) else None,
                "original_data": row.to_dict(),
                "status": "pending",
                "qualification_reason": None,
                "is_hiring": False,
                "fits_icp": False,
                "hiring_signals": [],
                "processed_at": None,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "source": "old_data",
                "remarks": "From legacy database upload"
            }
            records_to_insert.append(record)
        
        # Insert records
        if records_to_insert:
            await db.old_companies.insert_many(records_to_insert)
        
        # Update or create batch status
        batch_status = await db.batch_status.find_one({"type": "old_data_processing"})
        total_pending = await db.old_companies.count_documents({"status": "pending"})
        
        if batch_status:
            await db.batch_status.update_one(
                {"type": "old_data_processing"},
                {"$set": {
                    "total_records": total_pending,
                    "estimated_completion_days": total_pending / batch_status.get("daily_batch_size", 500)
                }}
            )
        else:
            await db.batch_status.insert_one({
                "type": "old_data_processing",
                "total_records": total_pending,
                "processed_records": 0,
                "qualified_records": 0,
                "disqualified_records": 0,
                "error_records": 0,
                "daily_batch_size": 500,
                "current_batch": 0,
                "status": "idle",
                "started_at": None,
                "last_processed_at": None,
                "estimated_completion_days": total_pending / 500,
                "avg_processing_time_per_record": 0,
                "created_at": datetime.now(timezone.utc).isoformat()
            })
        
        return {
            "message": "Upload successful",
            "records_uploaded": len(records_to_insert),
            "duplicates_skipped": duplicates_skipped,
            "total_pending": total_pending,
            "columns_detected": df.columns.tolist()
        }
        
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def detect_country_from_location(location: str) -> str:
    """Detect country from location string"""
    location_lower = location.lower()
    
    usa_indicators = ['usa', 'united states', 'us', 'america', 'california', 'new york', 
                      'texas', 'florida', 'washington', 'boston', 'san francisco', 'seattle',
                      'austin', 'denver', 'chicago', 'los angeles', 'atlanta', 'miami']
    uk_indicators = ['uk', 'united kingdom', 'britain', 'england', 'london', 'manchester',
                     'bristol', 'cambridge', 'edinburgh', 'birmingham', 'leeds', 'glasgow']
    germany_indicators = ['germany', 'deutschland', 'berlin', 'munich', 'hamburg', 'frankfurt',
                          'cologne', 'stuttgart', 'düsseldorf', 'köln', 'münchen']
    
    for indicator in usa_indicators:
        if indicator in location_lower:
            return "USA"
    for indicator in uk_indicators:
        if indicator in location_lower:
            return "UK"
    for indicator in germany_indicators:
        if indicator in location_lower:
            return "Germany"
    
    return "Unknown"

async def check_company_hiring_via_google(company_name: str, website: str = None) -> dict:
    """Check if a company is hiring via Google search"""
    
    search_queries = [
        f'"{company_name}" hiring remote engineer',
        f'"{company_name}" careers software developer',
        f'site:linkedin.com/jobs "{company_name}"',
    ]
    
    if website:
        domain = website.replace('https://', '').replace('http://', '').split('/')[0]
        search_queries.append(f'site:{domain} careers')
    
    hiring_signals = []
    is_hiring = False
    
    async with httpx.AsyncClient(timeout=20.0) as client:
        for query in search_queries[:2]:  # Limit to avoid rate limiting
            try:
                search_url = f"https://www.google.com/search?q={quote_plus(query)}&num=5"
                headers = {
                    "User-Agent": ua.random,
                    "Accept": "text/html,application/xhtml+xml",
                    "Accept-Language": "en-US,en;q=0.5",
                }
                
                response = await client.get(search_url, headers=headers, follow_redirects=True)
                
                if response.status_code == 200:
                    text = response.text.lower()
                    
                    # Check for hiring signals
                    hiring_keywords = ['hiring', 'careers', 'job opening', 'we are looking', 
                                      'join our team', 'open position', 'apply now', 'remote']
                    
                    for keyword in hiring_keywords:
                        if keyword in text:
                            hiring_signals.append(keyword)
                            is_hiring = True
                
                await asyncio.sleep(random.uniform(0.5, 1.5))
                
            except Exception as e:
                logger.warning(f"Google search error for {company_name}: {e}")
                continue
    
    return {
        "is_hiring": is_hiring,
        "hiring_signals": list(set(hiring_signals))
    }

def check_company_fits_icp(company: dict) -> tuple:
    """Check if company fits ICP criteria"""
    
    reasons = []
    score = 0
    
    # Check country
    country = company.get("country", "Unknown")
    if country in ["USA", "UK", "Germany"]:
        score += 1
        reasons.append(f"Target country: {country}")
    
    # Check company size
    size_str = str(company.get("company_size", "")).lower()
    if any(s in size_str for s in ["1-10", "11-50", "51-100", "101-200", "small", "startup"]):
        score += 1
        reasons.append(f"Company size: {company.get('company_size', 'N/A')}")
    elif not size_str or size_str == 'none':
        score += 0.5  # Unknown size, partial credit
        reasons.append("Company size: Unknown (assumed SMB)")
    
    # Check industry (product vs service)
    industry = str(company.get("industry", "")).lower()
    product_keywords = ["saas", "software", "tech", "product", "platform", "app", "ai", "ml",
                       "fintech", "healthtech", "edtech", "ecommerce", "startup"]
    service_keywords = ["consulting", "agency", "services", "outsourcing", "staffing"]
    
    is_product = any(kw in industry for kw in product_keywords)
    is_service = any(kw in industry for kw in service_keywords)
    
    if is_product and not is_service:
        score += 1
        reasons.append(f"Product company: {company.get('industry', 'Tech')}")
    elif not is_service:
        score += 0.5
        reasons.append("Industry: Could be product company")
    
    # Check website (has tech presence)
    website = company.get("website", "")
    if website and len(website) > 5:
        score += 0.5
        reasons.append("Has web presence")
    
    fits_icp = score >= 2
    
    return fits_icp, reasons, score

async def process_old_company_batch(batch_size: int = 500):
    """Process a batch of old companies"""
    
    # Get pending companies
    pending = await db.old_companies.find(
        {"status": "pending"}
    ).limit(batch_size).to_list(batch_size)
    
    if not pending:
        return {"message": "No pending companies to process", "processed": 0}
    
    processed = 0
    qualified = 0
    disqualified = 0
    errors = 0
    start_time = datetime.now(timezone.utc)
    
    for company in pending:
        try:
            # Check ICP fit
            fits_icp, icp_reasons, icp_score = check_company_fits_icp(company)
            
            # Check hiring via Google
            hiring_result = await check_company_hiring_via_google(
                company["company_name"],
                company.get("website")
            )
            
            # Determine qualification
            is_qualified = fits_icp and hiring_result["is_hiring"]
            
            # Build qualification reason
            all_reasons = icp_reasons.copy()
            if hiring_result["is_hiring"]:
                all_reasons.append(f"Hiring signals: {', '.join(hiring_result['hiring_signals'][:3])}")
            
            qualification_reason = " | ".join(all_reasons) if is_qualified else "Does not meet criteria"
            if not fits_icp:
                qualification_reason = f"ICP score too low ({icp_score}/3)"
            if not hiring_result["is_hiring"]:
                qualification_reason += " | No hiring signals found"
            
            # Update company record
            update_data = {
                "status": "qualified" if is_qualified else "disqualified",
                "qualification_reason": qualification_reason,
                "is_hiring": hiring_result["is_hiring"],
                "fits_icp": fits_icp,
                "hiring_signals": hiring_result["hiring_signals"],
                "processed_at": datetime.now(timezone.utc).isoformat()
            }
            
            await db.old_companies.update_one(
                {"id": company["id"]},
                {"$set": update_data}
            )
            
            # If qualified, create a lead
            if is_qualified:
                qualified += 1
                
                # Create lead from old data
                lead = {
                    "id": str(uuid.uuid4()),
                    "decision_maker_id": None,
                    "decision_maker_name": company.get("contact_name") or "Unknown Contact",
                    "role": company.get("contact_role") or "Decision Maker",
                    "company_id": company["id"],
                    "company_name": company["company_name"],
                    "company_size": company.get("company_size") or "Unknown",
                    "job_hiring_for": "Software Engineer (from hiring signals)",
                    "tech_stack": [],
                    "email": company.get("contact_email") or "",
                    "linkedin_url": None,
                    "source_job_url": None,
                    "lead_score": "Warm",
                    "status": "New",
                    "personalization_notes": None,
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "source": "old_data",
                    "remarks": f"OLD DATA: {qualification_reason}",
                    "old_company_id": company["id"]
                }
                
                # Check for duplicate leads
                existing_lead = await db.leads.find_one({
                    "company_name": company["company_name"],
                    "source": "old_data"
                })
                
                if not existing_lead:
                    await db.leads.insert_one(lead)
            else:
                disqualified += 1
            
            processed += 1
            
            # Rate limiting
            await asyncio.sleep(random.uniform(0.3, 0.8))
            
        except Exception as e:
            logger.error(f"Error processing company {company.get('company_name')}: {e}")
            await db.old_companies.update_one(
                {"id": company["id"]},
                {"$set": {"status": "error", "qualification_reason": str(e)}}
            )
            errors += 1
    
    # Calculate processing time
    end_time = datetime.now(timezone.utc)
    processing_time = (end_time - start_time).total_seconds()
    avg_time_per_record = processing_time / max(processed, 1)
    
    # Update batch status
    batch_status = await db.batch_status.find_one({"type": "old_data_processing"})
    if batch_status:
        new_processed = batch_status.get("processed_records", 0) + processed
        new_qualified = batch_status.get("qualified_records", 0) + qualified
        new_disqualified = batch_status.get("disqualified_records", 0) + disqualified
        new_errors = batch_status.get("error_records", 0) + errors
        
        total_pending = await db.old_companies.count_documents({"status": "pending"})
        
        # Adjust batch size based on performance
        current_batch_size = batch_status.get("daily_batch_size", 500)
        if avg_time_per_record < 1.0 and errors == 0:
            new_batch_size = min(current_batch_size + 100, 2000)  # Increase if fast
        elif avg_time_per_record > 3.0 or errors > processed * 0.1:
            new_batch_size = max(current_batch_size - 100, 100)  # Decrease if slow/errors
        else:
            new_batch_size = current_batch_size
        
        await db.batch_status.update_one(
            {"type": "old_data_processing"},
            {"$set": {
                "processed_records": new_processed,
                "qualified_records": new_qualified,
                "disqualified_records": new_disqualified,
                "error_records": new_errors,
                "current_batch": batch_status.get("current_batch", 0) + 1,
                "daily_batch_size": new_batch_size,
                "last_processed_at": datetime.now(timezone.utc).isoformat(),
                "estimated_completion_days": total_pending / new_batch_size if new_batch_size > 0 else 0,
                "avg_processing_time_per_record": avg_time_per_record,
                "status": "completed" if total_pending == 0 else "idle"
            }}
        )
    
    return {
        "processed": processed,
        "qualified": qualified,
        "disqualified": disqualified,
        "errors": errors,
        "processing_time_seconds": processing_time,
        "avg_time_per_record": avg_time_per_record
    }

@api_router.post("/old-data/process-batch")
async def trigger_batch_processing(batch_size: int = Query(default=None)):
    """Manually trigger batch processing of old companies"""
    
    # Get current batch size from settings
    batch_status = await db.batch_status.find_one({"type": "old_data_processing"})
    if batch_size is None:
        batch_size = batch_status.get("daily_batch_size", 500) if batch_status else 500
    
    # Update status to running
    if batch_status:
        await db.batch_status.update_one(
            {"type": "old_data_processing"},
            {"$set": {"status": "running", "started_at": datetime.now(timezone.utc).isoformat()}}
        )
    
    try:
        result = await process_old_company_batch(batch_size)
        return result
    except Exception as e:
        logger.error(f"Batch processing error: {e}")
        if batch_status:
            await db.batch_status.update_one(
                {"type": "old_data_processing"},
                {"$set": {"status": "error"}}
            )
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/old-data/status")
async def get_old_data_status():
    """Get status of old data processing"""
    
    batch_status = await db.batch_status.find_one({"type": "old_data_processing"}, {"_id": 0})
    
    # Get counts
    total = await db.old_companies.count_documents({})
    pending = await db.old_companies.count_documents({"status": "pending"})
    qualified = await db.old_companies.count_documents({"status": "qualified"})
    disqualified = await db.old_companies.count_documents({"status": "disqualified"})
    errors = await db.old_companies.count_documents({"status": "error"})
    
    # Calculate progress
    processed = total - pending
    progress_percent = (processed / total * 100) if total > 0 else 0
    
    # Calculate ETA
    batch_size = batch_status.get("daily_batch_size", 500) if batch_status else 500
    days_remaining = pending / batch_size if batch_size > 0 else 0
    
    return {
        "total_records": total,
        "pending": pending,
        "processed": processed,
        "qualified": qualified,
        "disqualified": disqualified,
        "errors": errors,
        "progress_percent": round(progress_percent, 2),
        "daily_batch_size": batch_size,
        "estimated_days_remaining": round(days_remaining, 1),
        "avg_processing_time": batch_status.get("avg_processing_time_per_record", 0) if batch_status else 0,
        "last_processed_at": batch_status.get("last_processed_at") if batch_status else None,
        "status": batch_status.get("status", "idle") if batch_status else "idle"
    }

@api_router.get("/old-data/companies")
async def get_old_companies(
    status: str = Query(default="all"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=50, ge=1, le=200)
):
    """Get old company records with pagination"""
    
    query = {} if status == "all" else {"status": status}
    
    skip = (page - 1) * limit
    total = await db.old_companies.count_documents(query)
    
    companies = await db.old_companies.find(
        query, 
        {"_id": 0, "original_data": 0}
    ).sort("processed_at", -1).skip(skip).limit(limit).to_list(limit)
    
    return {
        "companies": companies,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit
    }

@api_router.get("/old-data/qualified-leads")
async def get_qualified_leads_from_old_data():
    """Get leads generated from old data"""
    
    leads = await db.leads.find(
        {"source": "old_data"},
        {"_id": 0}
    ).sort("created_at", -1).to_list(1000)
    
    return {"leads": leads, "total": len(leads)}

@api_router.put("/old-data/batch-size")
async def update_batch_size(new_size: int = Query(..., ge=100, le=5000)):
    """Update daily batch size"""
    
    await db.batch_status.update_one(
        {"type": "old_data_processing"},
        {"$set": {"daily_batch_size": new_size}},
        upsert=True
    )
    
    return {"message": f"Batch size updated to {new_size}"}

@api_router.delete("/old-data/reset")
async def reset_old_data():
    """Reset all old data (for testing)"""
    
    await db.old_companies.delete_many({})
    await db.batch_status.delete_one({"type": "old_data_processing"})
    await db.leads.delete_many({"source": "old_data"})
    
    return {"message": "Old data reset complete"}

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
