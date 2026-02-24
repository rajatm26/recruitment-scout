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
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
  DropdownMenuSeparator,
} from "@/components/ui/dropdown-menu";
import { 
  Database, 
  RefreshCw, 
  Download,
  MoreVertical,
  Flame,
  ThermometerSun,
  Snowflake,
  Mail,
  Linkedin,
  ExternalLink,
  Sparkles,
  FileSpreadsheet
} from "lucide-react";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export default function LeadsCRM() {
  const [leads, setLeads] = useState([]);
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [scoreFilter, setScoreFilter] = useState("all");
  const [statusFilter, setStatusFilter] = useState("all");

  const fetchLeads = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API}/leads?score=${scoreFilter}&status=${statusFilter}`);
      setLeads(response.data.leads || []);
    } catch (error) {
      console.error("Failed to fetch leads:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLeads();
  }, [scoreFilter, statusFilter]);

  const generateLeads = async () => {
    setGenerating(true);
    try {
      const response = await axios.post(`${API}/leads/generate`);
      toast.success(`Generated ${response.data.total} leads`);
      fetchLeads();
    } catch (error) {
      toast.error("Failed to generate leads");
      console.error(error);
    } finally {
      setGenerating(false);
    }
  };

  const updateLeadScore = async (leadId, score) => {
    try {
      await axios.put(`${API}/leads/${leadId}/score?score=${score}`);
      toast.success("Score updated");
      fetchLeads();
    } catch (error) {
      toast.error("Failed to update score");
    }
  };

  const updateLeadStatus = async (leadId, status) => {
    try {
      await axios.put(`${API}/leads/${leadId}/status?status=${status}`);
      toast.success("Status updated");
      fetchLeads();
    } catch (error) {
      toast.error("Failed to update status");
    }
  };

  const exportLeads = async () => {
    try {
      const response = await axios.get(`${API}/export/leads`, {
        responseType: 'blob'
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'leads_export.csv');
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success("Leads exported to CSV");
    } catch (error) {
      toast.error("Export failed");
    }
  };

  const exportCompanies = async () => {
    try {
      const response = await axios.get(`${API}/export/companies`, {
        responseType: 'blob'
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'companies_export.csv');
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success("Companies exported to CSV");
    } catch (error) {
      toast.error("Export failed");
    }
  };

  const LeadScoreBadge = ({ score }) => {
    const config = {
      Hot: { icon: Flame, class: "hot", color: "text-orange-500" },
      Warm: { icon: ThermometerSun, class: "warm", color: "text-yellow-600" },
      Cold: { icon: Snowflake, class: "cold", color: "text-sky-500" },
    };
    const { icon: Icon, class: className, color } = config[score] || config.Warm;
    
    return (
      <span className={`score-badge ${className} cursor-pointer hover:opacity-80 transition-opacity`}>
        <Icon className={`w-3 h-3 ${color}`} />
        {score}
      </span>
    );
  };

  const StatusBadge = ({ status }) => {
    const statusClass = {
      New: "new",
      Contacted: "contacted",
      Responded: "responded",
      Closed: "closed"
    };
    
    return (
      <span className={`status-badge ${statusClass[status] || 'new'}`}>
        {status}
      </span>
    );
  };

  const stats = {
    total: leads.length,
    hot: leads.filter(l => l.lead_score === "Hot").length,
    warm: leads.filter(l => l.lead_score === "Warm").length,
    cold: leads.filter(l => l.lead_score === "Cold").length,
  };

  return (
    <div className="page-content">
      <div className="page-header mb-6 -mx-8 -mt-8 px-8 pt-6 pb-4 bg-white border-b border-border flex items-center justify-between">
        <div>
          <h1 className="page-title" data-testid="leads-crm-title">Leads CRM</h1>
          <p className="page-subtitle">
            Manage and export your lead database
          </p>
        </div>
        <div className="flex items-center gap-3">
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="outline" className="gap-2" data-testid="export-btn">
                <Download className="w-4 h-4" />
                Export
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem onClick={exportLeads}>
                <FileSpreadsheet className="w-4 h-4 mr-2" />
                Export Leads (CSV)
              </DropdownMenuItem>
              <DropdownMenuItem onClick={exportCompanies}>
                <FileSpreadsheet className="w-4 h-4 mr-2" />
                Export Companies (CSV)
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
          
          <Button 
            onClick={generateLeads} 
            disabled={generating}
            className="gap-2"
            data-testid="generate-leads-btn"
          >
            {generating ? (
              <RefreshCw className="w-4 h-4 animate-spin" />
            ) : (
              <Sparkles className="w-4 h-4" />
            )}
            {generating ? "Generating..." : "Generate Leads"}
          </Button>
        </div>
      </div>

      {/* Stats Summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <div className="bg-white border border-border rounded-xl p-4">
          <p className="text-sm text-muted-foreground">Total Leads</p>
          <p className="text-2xl font-bold mt-1" style={{ fontFamily: 'Outfit, sans-serif' }}>
            {stats.total}
          </p>
        </div>
        <div className="bg-white border border-border rounded-xl p-4">
          <p className="text-sm text-muted-foreground flex items-center gap-1">
            <Flame className="w-4 h-4 text-orange-500" /> Hot
          </p>
          <p className="text-2xl font-bold mt-1 text-orange-500" style={{ fontFamily: 'Outfit, sans-serif' }}>
            {stats.hot}
          </p>
        </div>
        <div className="bg-white border border-border rounded-xl p-4">
          <p className="text-sm text-muted-foreground flex items-center gap-1">
            <ThermometerSun className="w-4 h-4 text-yellow-600" /> Warm
          </p>
          <p className="text-2xl font-bold mt-1 text-yellow-600" style={{ fontFamily: 'Outfit, sans-serif' }}>
            {stats.warm}
          </p>
        </div>
        <div className="bg-white border border-border rounded-xl p-4">
          <p className="text-sm text-muted-foreground flex items-center gap-1">
            <Snowflake className="w-4 h-4 text-sky-500" /> Cold
          </p>
          <p className="text-2xl font-bold mt-1 text-sky-500" style={{ fontFamily: 'Outfit, sans-serif' }}>
            {stats.cold}
          </p>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-4 mb-6">
        <Select value={scoreFilter} onValueChange={setScoreFilter}>
          <SelectTrigger className="w-[150px]" data-testid="filter-score">
            <SelectValue placeholder="Lead Score" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Scores</SelectItem>
            <SelectItem value="Hot">Hot</SelectItem>
            <SelectItem value="Warm">Warm</SelectItem>
            <SelectItem value="Cold">Cold</SelectItem>
          </SelectContent>
        </Select>

        <Select value={statusFilter} onValueChange={setStatusFilter}>
          <SelectTrigger className="w-[150px]" data-testid="filter-status">
            <SelectValue placeholder="Status" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Statuses</SelectItem>
            <SelectItem value="New">New</SelectItem>
            <SelectItem value="Contacted">Contacted</SelectItem>
            <SelectItem value="Responded">Responded</SelectItem>
            <SelectItem value="Closed">Closed</SelectItem>
          </SelectContent>
        </Select>
        
        <Button variant="ghost" size="sm" onClick={fetchLeads} disabled={loading}>
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
        </Button>
      </div>

      {/* Leads Table */}
      <div className="table-container">
        {leads.length === 0 ? (
          <div className="empty-state">
            <Database className="w-12 h-12 text-muted-foreground mb-4" />
            <p className="text-muted-foreground">No leads yet</p>
            <p className="text-sm text-muted-foreground mt-1">
              Run the pipeline or generate leads to populate your CRM
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <Table className="data-table">
              <TableHeader>
                <TableRow>
                  <TableHead className="w-[180px]">Name</TableHead>
                  <TableHead>Role</TableHead>
                  <TableHead>Company</TableHead>
                  <TableHead>Hiring For</TableHead>
                  <TableHead>Tech Stack</TableHead>
                  <TableHead>Score</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Source</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {leads.map((lead) => (
                  <TableRow key={lead.id} className={`animate-fade-in ${lead.source === 'old_data' ? 'bg-amber-50/50' : ''}`}>
                    <TableCell>
                      <div className="flex items-center gap-3">
                        <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
                          lead.source === 'old_data' ? 'bg-amber-100 text-amber-700' : 'bg-primary/10 text-primary'
                        }`}>
                          {lead.decision_maker_name.split(' ').map(n => n[0]).join('')}
                        </div>
                        <div>
                          <p className="font-medium">{lead.decision_maker_name}</p>
                          <p className="text-xs text-muted-foreground">{lead.email}</p>
                        </div>
                      </div>
                    </TableCell>
                    <TableCell>
                      <span className="text-sm">{lead.role}</span>
                    </TableCell>
                    <TableCell>
                      <div>
                        <p className="font-medium">{lead.company_name}</p>
                        <p className="text-xs text-muted-foreground">{lead.company_size} employees</p>
                      </div>
                    </TableCell>
                    <TableCell>
                      <span className="text-sm">{lead.job_hiring_for}</span>
                    </TableCell>
                    <TableCell>
                      <div className="tech-tags">
                        {lead.tech_stack?.slice(0, 2).map(tech => (
                          <span key={tech} className="tech-tag">{tech}</span>
                        ))}
                        {lead.tech_stack?.length > 2 && (
                          <span className="tech-tag">+{lead.tech_stack.length - 2}</span>
                        )}
                      </div>
                    </TableCell>
                    <TableCell>
                      <DropdownMenu>
                        <DropdownMenuTrigger>
                          <LeadScoreBadge score={lead.lead_score} />
                        </DropdownMenuTrigger>
                        <DropdownMenuContent>
                          <DropdownMenuItem onClick={() => updateLeadScore(lead.id, "Hot")}>
                            <Flame className="w-4 h-4 mr-2 text-orange-500" /> Hot
                          </DropdownMenuItem>
                          <DropdownMenuItem onClick={() => updateLeadScore(lead.id, "Warm")}>
                            <ThermometerSun className="w-4 h-4 mr-2 text-yellow-600" /> Warm
                          </DropdownMenuItem>
                          <DropdownMenuItem onClick={() => updateLeadScore(lead.id, "Cold")}>
                            <Snowflake className="w-4 h-4 mr-2 text-sky-500" /> Cold
                          </DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </TableCell>
                    <TableCell>
                      <DropdownMenu>
                        <DropdownMenuTrigger>
                          <StatusBadge status={lead.status} />
                        </DropdownMenuTrigger>
                        <DropdownMenuContent>
                          <DropdownMenuItem onClick={() => updateLeadStatus(lead.id, "New")}>New</DropdownMenuItem>
                          <DropdownMenuItem onClick={() => updateLeadStatus(lead.id, "Contacted")}>Contacted</DropdownMenuItem>
                          <DropdownMenuItem onClick={() => updateLeadStatus(lead.id, "Responded")}>Responded</DropdownMenuItem>
                          <DropdownMenuItem onClick={() => updateLeadStatus(lead.id, "Closed")}>Closed</DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </TableCell>
                    <TableCell>
                      {lead.source === "old_data" ? (
                        <div>
                          <span className="text-xs px-2 py-1 bg-amber-100 text-amber-700 rounded font-medium">
                            OLD DATA
                          </span>
                          {lead.remarks && (
                            <p className="text-xs text-muted-foreground mt-1 max-w-[150px] truncate" title={lead.remarks}>
                              {lead.remarks.replace('OLD DATA: ', '')}
                            </p>
                          )}
                        </div>
                      ) : (
                        <span className="text-xs px-2 py-1 bg-green-100 text-green-700 rounded">
                          Pipeline
                        </span>
                      )}
                    </TableCell>
                    <TableCell className="text-right">
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <Button variant="ghost" size="sm">
                            <MoreVertical className="w-4 h-4" />
                          </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                          <DropdownMenuItem onClick={() => window.open(`mailto:${lead.email}`, '_blank')}>
                            <Mail className="w-4 h-4 mr-2" /> Send Email
                          </DropdownMenuItem>
                          <DropdownMenuItem onClick={() => window.open(lead.linkedin_url, '_blank')}>
                            <Linkedin className="w-4 h-4 mr-2" /> View LinkedIn
                          </DropdownMenuItem>
                          <DropdownMenuSeparator />
                          <DropdownMenuItem onClick={() => window.open(lead.source_job_url, '_blank')}>
                            <ExternalLink className="w-4 h-4 mr-2" /> View Job Posting
                          </DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        )}
      </div>

      {/* CRM Fields Reference */}
      <div className="mt-6 p-4 bg-secondary rounded-xl">
        <p className="font-medium text-sm mb-2">CRM Export Fields:</p>
        <p className="text-xs text-muted-foreground">
          Name | Role | Company | Company Size | Job Hiring For | Tech Stack | Email | LinkedIn URL | Source Job URL | Lead Score | Status
        </p>
      </div>
    </div>
  );
}
