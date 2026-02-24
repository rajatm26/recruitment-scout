import { useState, useEffect } from "react";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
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
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import { 
  Building2, 
  RefreshCw, 
  ExternalLink,
  CheckCircle2,
  XCircle,
  HelpCircle,
  Sparkles,
  TrendingUp,
  Globe
} from "lucide-react";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export default function Companies() {
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(false);
  const [qualifying, setQualifying] = useState(false);
  const [statusFilter, setStatusFilter] = useState("all");

  const fetchCompanies = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API}/companies?status=${statusFilter}`);
      setCompanies(response.data.companies || []);
    } catch (error) {
      console.error("Failed to fetch companies:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCompanies();
  }, [statusFilter]);

  const qualifyCompanies = async () => {
    setQualifying(true);
    try {
      const response = await axios.post(`${API}/companies/qualify`);
      toast.success(`Qualified ${response.data.qualified_count} of ${response.data.total} companies`);
      fetchCompanies();
    } catch (error) {
      toast.error("Qualification failed");
      console.error(error);
    } finally {
      setQualifying(false);
    }
  };

  const updateStatus = async (companyId, status) => {
    try {
      await axios.put(`${API}/companies/${companyId}/status?status=${status}`);
      toast.success("Status updated");
      fetchCompanies();
    } catch (error) {
      toast.error("Failed to update status");
    }
  };

  const ICPScore = ({ score }) => (
    <TooltipProvider>
      <Tooltip>
        <TooltipTrigger>
          <div className="icp-score">
            {[1, 2, 3, 4, 5].map(i => (
              <div key={i} className={`icp-dot ${i <= score ? 'filled' : ''}`} />
            ))}
          </div>
        </TooltipTrigger>
        <TooltipContent>
          <p>ICP Score: {score}/5</p>
        </TooltipContent>
      </Tooltip>
    </TooltipProvider>
  );

  const QualificationBadge = ({ status }) => {
    const config = {
      Qualified: { icon: CheckCircle2, class: "qualified" },
      Disqualified: { icon: XCircle, class: "disqualified" },
      Pending: { icon: HelpCircle, class: "pending" },
    };
    const { icon: Icon, class: className } = config[status] || config.Pending;
    
    return (
      <span className={`qual-badge ${className}`}>
        <Icon className="w-3.5 h-3.5" />
        {status}
      </span>
    );
  };

  const qualifiedCount = companies.filter(c => c.qualification_status === "Qualified").length;
  const disqualifiedCount = companies.filter(c => c.qualification_status === "Disqualified").length;

  return (
    <div className="page-content">
      <div className="page-header mb-6 -mx-8 -mt-8 px-8 pt-6 pb-4 bg-white border-b border-border flex items-center justify-between">
        <div>
          <h1 className="page-title" data-testid="companies-title">Company Qualification</h1>
          <p className="page-subtitle">
            Evaluate companies against ICP criteria
          </p>
        </div>
        <Button 
          onClick={qualifyCompanies} 
          disabled={qualifying}
          className="gap-2"
          data-testid="qualify-companies-btn"
        >
          {qualifying ? (
            <RefreshCw className="w-4 h-4 animate-spin" />
          ) : (
            <Sparkles className="w-4 h-4" />
          )}
          {qualifying ? "Qualifying..." : "Qualify Companies"}
        </Button>
      </div>

      {/* Stats Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="bg-white border border-border rounded-xl p-4 flex items-center gap-4">
          <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center">
            <Building2 className="w-5 h-5 text-primary" />
          </div>
          <div>
            <p className="text-2xl font-bold" style={{ fontFamily: 'Outfit, sans-serif' }}>
              {companies.length}
            </p>
            <p className="text-sm text-muted-foreground">Total Companies</p>
          </div>
        </div>

        <div className="bg-white border border-border rounded-xl p-4 flex items-center gap-4">
          <div className="w-10 h-10 rounded-lg bg-green-100 flex items-center justify-center">
            <CheckCircle2 className="w-5 h-5 text-green-600" />
          </div>
          <div>
            <p className="text-2xl font-bold text-green-600" style={{ fontFamily: 'Outfit, sans-serif' }}>
              {qualifiedCount}
            </p>
            <p className="text-sm text-muted-foreground">Qualified</p>
          </div>
        </div>

        <div className="bg-white border border-border rounded-xl p-4 flex items-center gap-4">
          <div className="w-10 h-10 rounded-lg bg-red-100 flex items-center justify-center">
            <XCircle className="w-5 h-5 text-red-600" />
          </div>
          <div>
            <p className="text-2xl font-bold text-red-600" style={{ fontFamily: 'Outfit, sans-serif' }}>
              {disqualifiedCount}
            </p>
            <p className="text-sm text-muted-foreground">Disqualified</p>
          </div>
        </div>
      </div>

      {/* Filter */}
      <div className="flex items-center gap-4 mb-6">
        <Select value={statusFilter} onValueChange={setStatusFilter}>
          <SelectTrigger className="w-[180px]" data-testid="filter-status">
            <SelectValue placeholder="Filter by status" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Companies</SelectItem>
            <SelectItem value="Qualified">Qualified</SelectItem>
            <SelectItem value="Disqualified">Disqualified</SelectItem>
          </SelectContent>
        </Select>
        
        <Button variant="ghost" size="sm" onClick={fetchCompanies} disabled={loading}>
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
        </Button>
      </div>

      {/* Results Table */}
      <div className="table-container">
        {companies.length === 0 ? (
          <div className="empty-state">
            <Building2 className="w-12 h-12 text-muted-foreground mb-4" />
            <p className="text-muted-foreground">No companies yet</p>
            <p className="text-sm text-muted-foreground mt-1">
              Search for jobs first, then qualify companies
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <Table className="data-table">
              <TableHeader>
                <TableRow>
                  <TableHead className="w-[200px]">Company</TableHead>
                  <TableHead>Industry</TableHead>
                  <TableHead>Size</TableHead>
                  <TableHead>Location</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead>ICP Score</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {companies.map((company) => (
                  <TableRow key={company.id} className="animate-fade-in">
                    <TableCell>
                      <div>
                        <p className="font-medium">{company.name}</p>
                        <a 
                          href={company.website} 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="text-xs text-primary hover:underline flex items-center gap-1"
                        >
                          <Globe className="w-3 h-3" />
                          Website
                        </a>
                      </div>
                    </TableCell>
                    <TableCell>
                      <span className="text-sm">{company.industry || "N/A"}</span>
                    </TableCell>
                    <TableCell>
                      <span className="text-sm">{company.company_size} employees</span>
                    </TableCell>
                    <TableCell>
                      <div>
                        <span className="text-sm">{company.location}</span>
                        <p className="text-xs text-muted-foreground">{company.country}</p>
                      </div>
                    </TableCell>
                    <TableCell>
                      <span className={`text-xs px-2 py-1 rounded ${
                        company.company_type === "Product" 
                          ? "bg-primary/10 text-primary" 
                          : "bg-muted text-muted-foreground"
                      }`}>
                        {company.company_type}
                      </span>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-2">
                        <ICPScore score={company.icp_score} />
                        {company.is_scaling && (
                          <TooltipProvider>
                            <Tooltip>
                              <TooltipTrigger>
                                <TrendingUp className="w-4 h-4 text-green-500" />
                              </TooltipTrigger>
                              <TooltipContent>Scaling signal detected</TooltipContent>
                            </Tooltip>
                          </TooltipProvider>
                        )}
                      </div>
                    </TableCell>
                    <TableCell>
                      <QualificationBadge status={company.qualification_status} />
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex items-center justify-end gap-2">
                        {company.qualification_status !== "Qualified" && (
                          <Button 
                            variant="ghost" 
                            size="sm"
                            onClick={() => updateStatus(company.id, "Qualified")}
                            className="text-green-600 hover:text-green-700 hover:bg-green-50"
                          >
                            <CheckCircle2 className="w-4 h-4" />
                          </Button>
                        )}
                        {company.qualification_status !== "Disqualified" && (
                          <Button 
                            variant="ghost" 
                            size="sm"
                            onClick={() => updateStatus(company.id, "Disqualified")}
                            className="text-red-600 hover:text-red-700 hover:bg-red-50"
                          >
                            <XCircle className="w-4 h-4" />
                          </Button>
                        )}
                        <Button 
                          variant="ghost" 
                          size="sm"
                          onClick={() => window.open(company.linkedin_url, '_blank')}
                        >
                          <ExternalLink className="w-4 h-4" />
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        )}
      </div>

      {/* ICP Criteria Reference */}
      <div className="mt-6 p-4 bg-secondary rounded-xl">
        <p className="font-medium text-sm mb-2">ICP Criteria (5 points max):</p>
        <div className="flex flex-wrap gap-4 text-sm text-muted-foreground">
          <span>• Product company</span>
          <span>• 1-200 employees</span>
          <span>• Remote-friendly</span>
          <span>• Funding signals</span>
          <span>• Growth signals</span>
        </div>
      </div>
    </div>
  );
}
