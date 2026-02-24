import { useState, useEffect } from "react";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { 
  TrendingUp, 
  Users, 
  Building2, 
  Mail, 
  Flame,
  ThermometerSun,
  Snowflake,
  Play,
  RefreshCw,
  ArrowRight
} from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [runningPipeline, setRunningPipeline] = useState(false);

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API}/dashboard/stats`);
      setStats(response.data);
    } catch (error) {
      console.error("Failed to fetch stats:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
  }, []);

  const runPipeline = async () => {
    setRunningPipeline(true);
    try {
      const response = await axios.post(`${API}/pipeline/run?job_count=30`);
      toast.success(response.data.summary);
      fetchStats();
    } catch (error) {
      toast.error("Pipeline failed to run");
      console.error(error);
    } finally {
      setRunningPipeline(false);
    }
  };

  const funnelColors = [
    "hsl(145, 60%, 25%)",
    "hsl(145, 55%, 30%)",
    "hsl(145, 50%, 35%)",
    "hsl(24, 90%, 55%)",
    "hsl(24, 85%, 50%)"
  ];

  if (loading) {
    return (
      <div className="page-content">
        <div className="flex items-center justify-center h-64">
          <RefreshCw className="w-8 h-8 animate-spin text-primary" />
        </div>
      </div>
    );
  }

  return (
    <div className="page-content">
      <div className="page-header mb-8 -mx-8 -mt-8 px-8 pt-6 pb-4 bg-white border-b border-border flex items-center justify-between">
        <div>
          <h1 className="page-title" data-testid="dashboard-title">Dashboard</h1>
          <p className="page-subtitle">Oak Tree AI Growth Agent Overview</p>
        </div>
        <Button 
          onClick={runPipeline} 
          disabled={runningPipeline}
          className="gap-2"
          data-testid="run-pipeline-btn"
        >
          {runningPipeline ? (
            <RefreshCw className="w-4 h-4 animate-spin" />
          ) : (
            <Play className="w-4 h-4" />
          )}
          {runningPipeline ? "Running..." : "Run Pipeline"}
        </Button>
      </div>

      {/* Stats Grid */}
      <div className="stats-grid mb-8">
        <div className="stat-card card-hover" data-testid="stat-total-leads">
          <div className="flex items-center justify-between mb-2">
            <span className="stat-label">Total Leads</span>
            <Users className="w-5 h-5 text-primary" />
          </div>
          <div className="stat-value">{stats?.total_leads || 0}</div>
          <div className="stat-change positive">Ready for outreach</div>
        </div>

        <div className="stat-card card-hover" data-testid="stat-hot-leads">
          <div className="flex items-center justify-between mb-2">
            <span className="stat-label">Hot Leads</span>
            <Flame className="w-5 h-5 text-accent" />
          </div>
          <div className="stat-value" style={{ color: 'hsl(24, 90%, 55%)' }}>
            {stats?.hot_leads || 0}
          </div>
          <div className="stat-change positive">High conversion potential</div>
        </div>

        <div className="stat-card card-hover" data-testid="stat-qualified-companies">
          <div className="flex items-center justify-between mb-2">
            <span className="stat-label">Qualified Companies</span>
            <Building2 className="w-5 h-5 text-primary" />
          </div>
          <div className="stat-value">{stats?.qualified_companies || 0}</div>
          <div className="stat-change">of {stats?.total_companies || 0} total</div>
        </div>

        <div className="stat-card card-hover" data-testid="stat-emails-sent">
          <div className="flex items-center justify-between mb-2">
            <span className="stat-label">Emails Sent</span>
            <Mail className="w-5 h-5 text-primary" />
          </div>
          <div className="stat-value">{stats?.emails_sent || 0}</div>
          <div className="stat-change positive">
            {stats?.response_rate || 0}% response rate
          </div>
        </div>
      </div>

      {/* Lead Score Breakdown & Funnel */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Lead Score Breakdown */}
        <div className="bg-white border border-border rounded-xl p-6">
          <h3 className="font-semibold mb-6" style={{ fontFamily: 'Outfit, sans-serif' }}>
            Lead Score Distribution
          </h3>
          <div className="space-y-4">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 rounded-lg bg-accent/10 flex items-center justify-center">
                <Flame className="w-6 h-6 text-accent" />
              </div>
              <div className="flex-1">
                <div className="flex items-center justify-between mb-1">
                  <span className="font-medium">Hot</span>
                  <span className="text-sm text-muted-foreground">{stats?.hot_leads || 0} leads</span>
                </div>
                <div className="h-2 bg-muted rounded-full overflow-hidden">
                  <div 
                    className="h-full bg-accent rounded-full transition-all duration-500"
                    style={{ 
                      width: `${stats?.total_leads ? (stats.hot_leads / stats.total_leads) * 100 : 0}%` 
                    }}
                  />
                </div>
              </div>
            </div>

            <div className="flex items-center gap-4">
              <div className="w-12 h-12 rounded-lg bg-yellow-500/10 flex items-center justify-center">
                <ThermometerSun className="w-6 h-6 text-yellow-600" />
              </div>
              <div className="flex-1">
                <div className="flex items-center justify-between mb-1">
                  <span className="font-medium">Warm</span>
                  <span className="text-sm text-muted-foreground">{stats?.warm_leads || 0} leads</span>
                </div>
                <div className="h-2 bg-muted rounded-full overflow-hidden">
                  <div 
                    className="h-full bg-yellow-500 rounded-full transition-all duration-500"
                    style={{ 
                      width: `${stats?.total_leads ? (stats.warm_leads / stats.total_leads) * 100 : 0}%` 
                    }}
                  />
                </div>
              </div>
            </div>

            <div className="flex items-center gap-4">
              <div className="w-12 h-12 rounded-lg bg-sky-500/10 flex items-center justify-center">
                <Snowflake className="w-6 h-6 text-sky-500" />
              </div>
              <div className="flex-1">
                <div className="flex items-center justify-between mb-1">
                  <span className="font-medium">Cold</span>
                  <span className="text-sm text-muted-foreground">{stats?.cold_leads || 0} leads</span>
                </div>
                <div className="h-2 bg-muted rounded-full overflow-hidden">
                  <div 
                    className="h-full bg-sky-500 rounded-full transition-all duration-500"
                    style={{ 
                      width: `${stats?.total_leads ? (stats.cold_leads / stats.total_leads) * 100 : 0}%` 
                    }}
                  />
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Conversion Funnel */}
        <div className="bg-white border border-border rounded-xl p-6">
          <h3 className="font-semibold mb-6" style={{ fontFamily: 'Outfit, sans-serif' }}>
            Conversion Funnel
          </h3>
          <div className="funnel-container">
            {stats?.funnel_data?.map((item, index) => (
              <div key={item.stage} className="relative">
                <div 
                  className="funnel-bar"
                  style={{ 
                    width: `${100 - (index * 15)}%`,
                    background: funnelColors[index],
                    marginLeft: `${index * 7.5}%`
                  }}
                >
                  <span className="truncate">{item.stage}</span>
                  <span className="ml-auto font-semibold">{item.count}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Pipeline Steps */}
      <div className="bg-white border border-border rounded-xl p-6">
        <h3 className="font-semibold mb-6" style={{ fontFamily: 'Outfit, sans-serif' }}>
          Pipeline Steps
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
          {[
            { label: "Job Search", desc: "Find remote hiring signals", step: 1 },
            { label: "Qualify Companies", desc: "Apply ICP filters", step: 2 },
            { label: "Find Decision Makers", desc: "Identify key contacts", step: 3 },
            { label: "Generate Leads", desc: "Create CRM records", step: 4 },
            { label: "Personalize & Send", desc: "AI email generation", step: 5 },
          ].map((item, idx) => (
            <div 
              key={item.step} 
              className={`pipeline-step ${stats?.total_leads > 0 ? 'completed' : ''}`}
            >
              <div className="step-number">{item.step}</div>
              <div>
                <p className="font-medium text-sm">{item.label}</p>
                <p className="text-xs text-muted-foreground">{item.desc}</p>
              </div>
              {idx < 4 && (
                <ArrowRight className="w-4 h-4 text-muted-foreground hidden md:block ml-auto" />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Quick Stats Bar */}
      {stats?.total_leads > 0 && (
        <div className="mt-6 p-4 bg-primary/5 border border-primary/20 rounded-xl">
          <div className="flex items-center justify-between flex-wrap gap-4">
            <div className="flex items-center gap-2">
              <TrendingUp className="w-5 h-5 text-primary" />
              <span className="font-medium">Pipeline Active</span>
            </div>
            <div className="flex items-center gap-6 text-sm">
              <span>
                <strong>{stats.total_leads}</strong> leads generated
              </span>
              <span>
                <strong>{stats.qualified_companies}</strong> companies qualified
              </span>
              <span>
                <strong>{stats.response_rate}%</strong> response rate
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
