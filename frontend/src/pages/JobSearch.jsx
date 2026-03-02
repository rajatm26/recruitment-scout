import { useState, useEffect } from "react";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Checkbox } from "@/components/ui/checkbox";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { 
  Search, 
  RefreshCw, 
  ExternalLink,
  MapPin,
  Calendar,
  Briefcase,
  Filter,
  Globe,
  Linkedin,
  Loader2,
  CheckCircle2,
  Clock
} from "lucide-react";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const JOB_TITLES = [
  "Software Engineer",
  "Backend Engineer",
  "Frontend Engineer",
  "Full Stack Developer",
  "DevOps Engineer",
  "Salesforce Developer",
];

const COUNTRIES = ["USA", "UK", "Germany"];

const PLATFORMS = [
  { key: "linkedin", name: "LinkedIn Jobs" },
  { key: "indeed", name: "Indeed" },
  { key: "wellfound", name: "Wellfound" },
  { key: "remoteok", name: "RemoteOK" },
  { key: "remoterocketship", name: "remoterocketship" },
  { key: "eurotechjobs", name: "EuroTechJobs" },
  { key: "talenthubstaff", name: "TalentHubStaff" },
  { key: "theirstack", name: "TheirStack" },
];

const COMPANY_SIZES = [
  { value: "1-10", label: "1-10 employees" },
  { value: "11-50", label: "11-50 employees" },
  { value: "51-100", label: "51-100 employees" },
  { value: "101-200", label: "101-200 employees" },
  { value: "201-500", label: "201-500 employees" },
  { value: "501+", label: "501+ employees" },
];

export default function JobSearch() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searching, setSearching] = useState(false);
  const [searchSource, setSearchSource] = useState("");
  
  // LinkedIn scrape state
  const [linkedinScraping, setLinkedinScraping] = useState(false);
  const [linkedinStatus, setLinkedinStatus] = useState(null);
  const [linkedinJobs, setLinkedinJobs] = useState([]);
  
  // Filters
  const [selectedCountries, setSelectedCountries] = useState(["USA", "UK", "Germany"]);
  const [selectedPlatforms, setSelectedPlatforms] = useState(PLATFORMS.map(p => p.key));
  const [selectedCompanySizes, setSelectedCompanySizes] = useState(COMPANY_SIZES.map(s => s.value));
  const [jobCount, setJobCount] = useState(20);

  const fetchJobs = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API}/jobs`);
      setJobs(response.data.jobs || []);
    } catch (error) {
      console.error("Failed to fetch jobs:", error);
    } finally {
      setLoading(false);
    }
  };

  const fetchLinkedinStatus = async () => {
    try {
      const response = await axios.get(`${API}/linkedin-scrape/status`);
      setLinkedinStatus(response.data);
      
      if (response.data.linkedin_jobs_in_db > 0) {
        const jobsResponse = await axios.get(`${API}/linkedin-scrape/jobs?limit=50`);
        setLinkedinJobs(jobsResponse.data.jobs || []);
      }
    } catch (error) {
      console.error("Failed to fetch LinkedIn status:", error);
    }
  };

  useEffect(() => {
    fetchJobs();
    fetchLinkedinStatus();
  }, []);

  // Poll LinkedIn status when scraping
  useEffect(() => {
    let interval;
    if (linkedinStatus?.status === "running") {
      interval = setInterval(fetchLinkedinStatus, 10000); // Check every 10 seconds
    }
    return () => clearInterval(interval);
  }, [linkedinStatus?.status]);

  const searchJobs = async () => {
    setSearching(true);
    try {
      const params = new URLSearchParams();
      selectedCountries.forEach(c => params.append('countries', c));
      selectedPlatforms.forEach(p => params.append('platforms', p));
      selectedCompanySizes.forEach(s => params.append('company_sizes', s));
      params.append('count', jobCount.toString());
      params.append('use_google_search', 'true');
      
      const response = await axios.post(`${API}/jobs/search?${params.toString()}`);
      setJobs(response.data.jobs || []);
      setSearchSource(response.data.source || "google_search");
      
      const platformsText = selectedPlatforms.length === PLATFORMS.length 
        ? "all platforms" 
        : `${selectedPlatforms.length} platforms`;
      const countriesText = selectedCountries.join(", ");
      const sizesText = selectedCompanySizes.length === COMPANY_SIZES.length
        ? "all sizes"
        : `${selectedCompanySizes.length} sizes`;
      
      toast.success(`Found ${response.data.total} jobs from ${platformsText} in ${countriesText} (${sizesText})`);
    } catch (error) {
      toast.error("Search failed - please try again");
      console.error(error);
    } finally {
      setSearching(false);
    }
  };

  const triggerLinkedinScrape = async () => {
    setLinkedinScraping(true);
    try {
      const response = await axios.post(`${API}/linkedin-scrape/trigger`, {
        job_titles: ["Software Engineer", "Backend Engineer", "Full Stack Developer"],
        countries: selectedCountries
      });
      
      toast.success(response.data.message);
      setLinkedinStatus({ status: "running", ...response.data });
      
      // Start polling
      setTimeout(fetchLinkedinStatus, 5000);
    } catch (error) {
      toast.error(error.response?.data?.detail || "Failed to trigger LinkedIn scrape");
    } finally {
      setLinkedinScraping(false);
    }
  };

  const toggleCountry = (country) => {
    setSelectedCountries(prev => 
      prev.includes(country) 
        ? prev.filter(c => c !== country)
        : [...prev, country]
    );
  };

  const togglePlatform = (platform) => {
    setSelectedPlatforms(prev => 
      prev.includes(platform) 
        ? prev.filter(p => p !== platform)
        : [...prev, platform]
    );
  };

  const toggleCompanySize = (size) => {
    setSelectedCompanySizes(prev => 
      prev.includes(size) 
        ? prev.filter(s => s !== size)
        : [...prev, size]
    );
  };

  const selectAllCompanySizes = () => {
    setSelectedCompanySizes(COMPANY_SIZES.map(s => s.value));
  };

  const clearCompanySizes = () => {
    setSelectedCompanySizes([]);
  };

  const platformColors = {
    "LinkedIn Jobs": "bg-blue-100 text-blue-700",
    "Indeed": "bg-purple-100 text-purple-700",
    "Wellfound": "bg-green-100 text-green-700",
    "RemoteOK": "bg-orange-100 text-orange-700",
    "remoterocketship": "bg-pink-100 text-pink-700",
    "EuroTechJobs": "bg-cyan-100 text-cyan-700",
    "TalentHubStaff": "bg-amber-100 text-amber-700",
  };

  return (
    <div className="page-content">
      <div className="page-header mb-6 -mx-8 -mt-8 px-8 pt-6 pb-4 bg-white border-b border-border">
        <h1 className="page-title" data-testid="job-search-title">Job Board Research</h1>
        <p className="page-subtitle">
          Scrape real job listings via Google Search from multiple platforms
        </p>
      </div>

      {/* Filters */}
      <div className="bg-white border border-border rounded-xl p-6 mb-6">
        <div className="flex items-center gap-2 mb-4">
          <Filter className="w-4 h-4 text-muted-foreground" />
          <span className="font-medium text-sm">Search Filters</span>
          <span className="ml-auto text-xs text-muted-foreground flex items-center gap-1">
            <Globe className="w-3 h-3" />
            Powered by Google Search
          </span>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {/* Countries */}
          <div>
            <label className="text-sm font-medium mb-2 block">Target Countries</label>
            <div className="space-y-2">
              {COUNTRIES.map(country => (
                <div key={country} className="flex items-center gap-2">
                  <Checkbox
                    id={country}
                    checked={selectedCountries.includes(country)}
                    onCheckedChange={() => toggleCountry(country)}
                    data-testid={`filter-country-${country.toLowerCase()}`}
                  />
                  <label htmlFor={country} className="text-sm cursor-pointer">
                    {country}
                  </label>
                </div>
              ))}
            </div>
          </div>

          {/* Platforms */}
          <div>
            <label className="text-sm font-medium mb-2 block">Job Platforms</label>
            <div className="space-y-1.5 max-h-40 overflow-y-auto">
              {PLATFORMS.map(platform => (
                <div key={platform.key} className="flex items-center gap-2">
                  <Checkbox
                    id={platform.key}
                    checked={selectedPlatforms.includes(platform.key)}
                    onCheckedChange={() => togglePlatform(platform.key)}
                    data-testid={`filter-platform-${platform.key}`}
                  />
                  <label htmlFor={platform.key} className="text-xs cursor-pointer">
                    {platform.name}
                  </label>
                </div>
              ))}
            </div>
          </div>

          {/* Company Size Filter */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-sm font-medium">Company Size (ICP)</label>
              <div className="flex gap-1">
                <button 
                  onClick={selectAllCompanySizes}
                  className="text-xs text-primary hover:underline"
                >
                  All
                </button>
                <span className="text-xs text-muted-foreground">|</span>
                <button 
                  onClick={clearCompanySizes}
                  className="text-xs text-primary hover:underline"
                >
                  None
                </button>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-1.5">
              {COMPANY_SIZES.map(size => (
                <div key={size.value} className="flex items-center gap-1.5">
                  <Checkbox
                    id={`size-${size.value}`}
                    checked={selectedCompanySizes.includes(size.value)}
                    onCheckedChange={() => toggleCompanySize(size.value)}
                    data-testid={`filter-size-${size.value}`}
                  />
                  <label htmlFor={`size-${size.value}`} className="text-xs cursor-pointer">
                    {size.label}
                  </label>
                </div>
              ))}
            </div>
          </div>

          {/* Job Count */}
          <div>
            <label className="text-sm font-medium mb-2 block">Results per Country</label>
            <Input
              type="number"
              value={jobCount}
              onChange={(e) => setJobCount(parseInt(e.target.value) || 20)}
              min={5}
              max={50}
              data-testid="filter-job-count"
            />
          </div>

          {/* Search Button */}
          <div className="flex items-end">
            <Button 
              onClick={searchJobs} 
              disabled={searching || selectedCountries.length === 0 || selectedPlatforms.length === 0}
              className="w-full gap-2"
              data-testid="search-jobs-btn"
            >
              {searching ? (
                <RefreshCw className="w-4 h-4 animate-spin" />
              ) : (
                <Search className="w-4 h-4" />
              )}
              {searching ? "Scraping..." : "Search Jobs"}
            </Button>
          </div>
        </div>
      </div>

      {/* LinkedIn Background Scraper Card */}
      <div className="bg-gradient-to-r from-blue-50 to-blue-100 border border-blue-200 rounded-xl p-6 mb-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-blue-600 flex items-center justify-center">
              <Linkedin className="w-5 h-5 text-white" />
            </div>
            <div>
              <h3 className="font-semibold text-blue-900">LinkedIn Jobs Scraper</h3>
              <p className="text-sm text-blue-700">
                {linkedinStatus?.status === "running" 
                  ? "Scraping in progress... (2-5 min)" 
                  : linkedinStatus?.status === "completed"
                    ? `${linkedinStatus.jobs_found || linkedinJobs.length} jobs collected`
                    : "Powered by Bright Data - High quality LinkedIn job data"
                }
              </p>
            </div>
          </div>
          
          <div className="flex items-center gap-3">
            {linkedinStatus?.status === "running" && (
              <div className="flex items-center gap-2 text-blue-700">
                <Loader2 className="w-4 h-4 animate-spin" />
                <span className="text-sm">Processing...</span>
              </div>
            )}
            {linkedinStatus?.status === "completed" && (
              <div className="flex items-center gap-2 text-green-600">
                <CheckCircle2 className="w-4 h-4" />
                <span className="text-sm">Complete</span>
              </div>
            )}
            <Button
              onClick={triggerLinkedinScrape}
              disabled={linkedinScraping || linkedinStatus?.status === "running"}
              variant={linkedinStatus?.status === "running" ? "outline" : "default"}
              className="gap-2"
              data-testid="trigger-linkedin-scrape-btn"
            >
              {linkedinScraping ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : linkedinStatus?.status === "running" ? (
                <Clock className="w-4 h-4" />
              ) : (
                <Linkedin className="w-4 h-4" />
              )}
              {linkedinScraping 
                ? "Starting..." 
                : linkedinStatus?.status === "running" 
                  ? "In Progress" 
                  : "Scrape LinkedIn"
              }
            </Button>
          </div>
        </div>
        
        {/* LinkedIn Jobs Preview */}
        {linkedinJobs.length > 0 && (
          <div className="mt-4 pt-4 border-t border-blue-200">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-blue-900">
                Recent LinkedIn Jobs ({linkedinJobs.length})
              </span>
              <Button variant="ghost" size="sm" onClick={fetchLinkedinStatus} className="text-blue-700">
                <RefreshCw className="w-3 h-3 mr-1" />
                Refresh
              </Button>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
              {linkedinJobs.slice(0, 6).map((job, idx) => (
                <div key={idx} className="bg-white rounded-lg p-3 text-sm">
                  <p className="font-medium text-blue-900 truncate">{job.company_name}</p>
                  <p className="text-blue-700 truncate">{job.job_title}</p>
                  <p className="text-xs text-blue-500">{job.location}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Results Table */}
      <div className="table-container">
        <div className="table-header">
          <div className="flex items-center gap-3 flex-wrap">
            <h3 className="table-title" data-testid="jobs-count">
              Job Listings ({jobs.length})
            </h3>
            {searchSource && (
              <span className={`text-xs px-2 py-0.5 rounded ${
                searchSource.includes("brightdata") 
                  ? "bg-orange-100 text-orange-700" 
                  : searchSource === "google_search" 
                    ? "bg-blue-100 text-blue-700" 
                    : searchSource.includes("serpapi")
                      ? "bg-green-100 text-green-700"
                      : "bg-gray-100 text-gray-700"
              }`}>
                {searchSource.includes("brightdata") 
                  ? "Bright Data" 
                  : searchSource.includes("serpapi")
                    ? "SerpApi"
                    : searchSource === "google_search" 
                      ? "Google Search" 
                      : searchSource}
              </span>
            )}
            {/* Active filters */}
            {jobs.length > 0 && (
              <div className="flex items-center gap-1 ml-2 flex-wrap">
                <span className="text-xs text-muted-foreground">Filters:</span>
                {selectedCountries.map(c => (
                  <span key={c} className="text-xs bg-purple-100 text-purple-700 px-1.5 py-0.5 rounded">
                    {c}
                  </span>
                ))}
                <span className="text-xs text-muted-foreground">
                  • {selectedPlatforms.length} platforms
                </span>
                <span className="text-xs text-muted-foreground">
                  • {selectedCompanySizes.length === COMPANY_SIZES.length ? "All sizes" : `${selectedCompanySizes.length} sizes`}
                </span>
              </div>
            )}
          </div>
          <Button variant="ghost" size="sm" onClick={fetchJobs} disabled={loading}>
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </Button>
        </div>

        {jobs.length === 0 ? (
          <div className="empty-state">
            <Briefcase className="w-12 h-12 text-muted-foreground mb-4" />
            <p className="text-muted-foreground">No job listings yet</p>
            <p className="text-sm text-muted-foreground mt-1">
              Click "Search Jobs" to find remote hiring opportunities
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <Table className="data-table">
              <TableHeader>
                <TableRow>
                  <TableHead className="w-[200px]">Company</TableHead>
                  <TableHead className="w-[180px]">Job Title</TableHead>
                  <TableHead>Location</TableHead>
                  <TableHead>Tech Stack</TableHead>
                  <TableHead>Posted</TableHead>
                  <TableHead>Platform</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {jobs.map((job) => (
                  <TableRow key={job.id} className="animate-fade-in">
                    <TableCell>
                      <div>
                        <p className="font-medium">{job.company_name}</p>
                        <p className="text-xs text-muted-foreground">{job.company_size} employees</p>
                      </div>
                    </TableCell>
                    <TableCell>
                      <span className="font-medium">{job.job_title}</span>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-1.5">
                        <MapPin className="w-3.5 h-3.5 text-muted-foreground" />
                        <span className="text-sm">{job.location}</span>
                      </div>
                      <span className="text-xs text-muted-foreground">{job.country}</span>
                    </TableCell>
                    <TableCell>
                      <div className="tech-tags">
                        {job.tech_stack?.slice(0, 3).map(tech => (
                          <span key={tech} className="tech-tag">{tech}</span>
                        ))}
                        {job.tech_stack?.length > 3 && (
                          <span className="tech-tag">+{job.tech_stack.length - 3}</span>
                        )}
                      </div>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-1.5">
                        <Calendar className="w-3.5 h-3.5 text-muted-foreground" />
                        <span className="text-sm">{job.posted_date}</span>
                      </div>
                    </TableCell>
                    <TableCell>
                      <span className={`text-xs px-2 py-1 rounded ${platformColors[job.source_platform] || 'bg-gray-100'}`}>
                        {job.source_platform}
                      </span>
                    </TableCell>
                    <TableCell className="text-right">
                      {job.job_url ? (
                        <a 
                          href={job.job_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center justify-center h-8 w-8 rounded-md hover:bg-muted transition-colors"
                          data-testid={`view-job-${job.id}`}
                          title="Open job listing"
                        >
                          <ExternalLink className="w-4 h-4" />
                        </a>
                      ) : (
                        <span className="text-xs text-muted-foreground">No link</span>
                      )}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        )}
      </div>

      {/* Info Banner */}
      <div className="mt-6 p-4 bg-primary/5 border border-primary/20 rounded-xl">
        <p className="text-sm text-foreground">
          <strong>Job Scraping:</strong> Job listings are scraped from LinkedIn, Indeed, 
          Wellfound, RemoteOK, remoterocketship, EuroTechJobs, TalentHubStaff, and TheirStack. 
          {searchSource?.includes("brightdata") 
            ? " Using Bright Data SERP API for reliable, high-volume scraping."
            : " Configure Bright Data in Settings for better results and higher volume."
          }
        </p>
      </div>
    </div>
  );
}
