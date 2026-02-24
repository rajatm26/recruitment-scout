import { useState, useEffect } from "react";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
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
  Users, 
  RefreshCw, 
  ExternalLink,
  CheckCircle2,
  AlertCircle,
  UserSearch,
  Mail,
  Linkedin,
  Building2
} from "lucide-react";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export default function DecisionMakers() {
  const [decisionMakers, setDecisionMakers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [identifying, setIdentifying] = useState(false);
  const [verifiedOnly, setVerifiedOnly] = useState(false);

  const fetchDecisionMakers = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API}/decision-makers?verified_only=${verifiedOnly}`);
      setDecisionMakers(response.data.decision_makers || []);
    } catch (error) {
      console.error("Failed to fetch decision makers:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDecisionMakers();
  }, [verifiedOnly]);

  const identifyDecisionMakers = async () => {
    setIdentifying(true);
    try {
      const response = await axios.post(`${API}/decision-makers/identify`);
      toast.success(`Found ${response.data.total} decision makers (${response.data.verified_count} verified)`);
      fetchDecisionMakers();
    } catch (error) {
      toast.error("Identification failed");
      console.error(error);
    } finally {
      setIdentifying(false);
    }
  };

  const roleColors = {
    CTO: "bg-purple-100 text-purple-700",
    CEO: "bg-blue-100 text-blue-700",
    "Co-founder": "bg-indigo-100 text-indigo-700",
    COO: "bg-teal-100 text-teal-700",
    "VP of Engineering": "bg-green-100 text-green-700",
    "Head of Engineering": "bg-emerald-100 text-emerald-700",
    "Director of Engineering": "bg-cyan-100 text-cyan-700",
  };

  const seniorityColors = {
    "C-Level": "bg-amber-100 text-amber-700",
    VP: "bg-orange-100 text-orange-700",
    Director: "bg-rose-100 text-rose-700",
    Head: "bg-pink-100 text-pink-700",
  };

  const verifiedCount = decisionMakers.filter(dm => dm.is_verified).length;

  return (
    <div className="page-content">
      <div className="page-header mb-6 -mx-8 -mt-8 px-8 pt-6 pb-4 bg-white border-b border-border flex items-center justify-between">
        <div>
          <h1 className="page-title" data-testid="decision-makers-title">Decision Makers</h1>
          <p className="page-subtitle">
            Key contacts at qualified companies (Apollo simulation)
          </p>
        </div>
        <Button 
          onClick={identifyDecisionMakers} 
          disabled={identifying}
          className="gap-2"
          data-testid="identify-dm-btn"
        >
          {identifying ? (
            <RefreshCw className="w-4 h-4 animate-spin" />
          ) : (
            <UserSearch className="w-4 h-4" />
          )}
          {identifying ? "Identifying..." : "Find Decision Makers"}
        </Button>
      </div>

      {/* Stats Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="bg-white border border-border rounded-xl p-4 flex items-center gap-4">
          <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center">
            <Users className="w-5 h-5 text-primary" />
          </div>
          <div>
            <p className="text-2xl font-bold" style={{ fontFamily: 'Outfit, sans-serif' }}>
              {decisionMakers.length}
            </p>
            <p className="text-sm text-muted-foreground">Total Contacts</p>
          </div>
        </div>

        <div className="bg-white border border-border rounded-xl p-4 flex items-center gap-4">
          <div className="w-10 h-10 rounded-lg bg-green-100 flex items-center justify-center">
            <CheckCircle2 className="w-5 h-5 text-green-600" />
          </div>
          <div>
            <p className="text-2xl font-bold text-green-600" style={{ fontFamily: 'Outfit, sans-serif' }}>
              {verifiedCount}
            </p>
            <p className="text-sm text-muted-foreground">Verified Emails</p>
          </div>
        </div>

        <div className="bg-white border border-border rounded-xl p-4 flex items-center gap-4">
          <div className="w-10 h-10 rounded-lg bg-purple-100 flex items-center justify-center">
            <Building2 className="w-5 h-5 text-purple-600" />
          </div>
          <div>
            <p className="text-2xl font-bold text-purple-600" style={{ fontFamily: 'Outfit, sans-serif' }}>
              {new Set(decisionMakers.map(dm => dm.company_id)).size}
            </p>
            <p className="text-sm text-muted-foreground">Companies Covered</p>
          </div>
        </div>
      </div>

      {/* Filter */}
      <div className="flex items-center gap-4 mb-6">
        <div className="flex items-center gap-2">
          <Checkbox
            id="verified-only"
            checked={verifiedOnly}
            onCheckedChange={setVerifiedOnly}
            data-testid="filter-verified"
          />
          <label htmlFor="verified-only" className="text-sm cursor-pointer">
            Verified emails only
          </label>
        </div>
        
        <Button variant="ghost" size="sm" onClick={fetchDecisionMakers} disabled={loading}>
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
        </Button>
      </div>

      {/* Results Table */}
      <div className="table-container">
        {decisionMakers.length === 0 ? (
          <div className="empty-state">
            <Users className="w-12 h-12 text-muted-foreground mb-4" />
            <p className="text-muted-foreground">No decision makers yet</p>
            <p className="text-sm text-muted-foreground mt-1">
              Qualify companies first, then identify decision makers
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <Table className="data-table">
              <TableHeader>
                <TableRow>
                  <TableHead className="w-[200px]">Name</TableHead>
                  <TableHead>Role</TableHead>
                  <TableHead>Company</TableHead>
                  <TableHead>Email</TableHead>
                  <TableHead>Seniority</TableHead>
                  <TableHead>Last Active</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {decisionMakers.map((dm) => (
                  <TableRow key={dm.id} className="animate-fade-in">
                    <TableCell>
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center text-sm font-medium text-primary">
                          {dm.name.split(' ').map(n => n[0]).join('')}
                        </div>
                        <span className="font-medium">{dm.name}</span>
                      </div>
                    </TableCell>
                    <TableCell>
                      <span className={`text-xs px-2 py-1 rounded ${roleColors[dm.role] || 'bg-gray-100'}`}>
                        {dm.role}
                      </span>
                    </TableCell>
                    <TableCell>
                      <span className="text-sm">{dm.company_name}</span>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-2">
                        <Mail className="w-3.5 h-3.5 text-muted-foreground" />
                        <span className="text-sm font-mono">{dm.email}</span>
                      </div>
                    </TableCell>
                    <TableCell>
                      <span className={`text-xs px-2 py-1 rounded ${seniorityColors[dm.seniority_level] || 'bg-gray-100'}`}>
                        {dm.seniority_level}
                      </span>
                    </TableCell>
                    <TableCell>
                      <span className="text-sm text-muted-foreground">{dm.last_active}</span>
                    </TableCell>
                    <TableCell>
                      <TooltipProvider>
                        <Tooltip>
                          <TooltipTrigger>
                            {dm.is_verified ? (
                              <div className="flex items-center gap-1 text-green-600">
                                <CheckCircle2 className="w-4 h-4" />
                                <span className="text-xs font-medium">Verified</span>
                              </div>
                            ) : (
                              <div className="flex items-center gap-1 text-amber-600">
                                <AlertCircle className="w-4 h-4" />
                                <span className="text-xs font-medium">Unverified</span>
                              </div>
                            )}
                          </TooltipTrigger>
                          <TooltipContent>
                            {dm.is_verified ? "Email verified via Apollo" : "Email not verified"}
                          </TooltipContent>
                        </Tooltip>
                      </TooltipProvider>
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex items-center justify-end gap-2">
                        <Button 
                          variant="ghost" 
                          size="sm"
                          onClick={() => window.open(`mailto:${dm.email}`, '_blank')}
                        >
                          <Mail className="w-4 h-4" />
                        </Button>
                        <Button 
                          variant="ghost" 
                          size="sm"
                          onClick={() => window.open(dm.linkedin_url, '_blank')}
                        >
                          <Linkedin className="w-4 h-4" />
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

      {/* Target Roles Reference */}
      <div className="mt-6 p-4 bg-secondary rounded-xl">
        <p className="font-medium text-sm mb-2">Target Roles (Priority Order):</p>
        <div className="flex flex-wrap gap-2">
          {["CTO", "VP of Engineering", "Head of Engineering", "Director of Engineering", "CEO", "Co-founder", "COO"].map((role, idx) => (
            <span 
              key={role} 
              className={`text-xs px-2 py-1 rounded ${roleColors[role] || 'bg-gray-100'}`}
            >
              {idx + 1}. {role}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
