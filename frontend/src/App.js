import "@/App.css";
import { BrowserRouter, Routes, Route, NavLink, useLocation } from "react-router-dom";
import { Toaster } from "@/components/ui/sonner";
import { 
  LayoutDashboard, 
  Search, 
  Building2, 
  Users, 
  Mail, 
  Database,
  TreeDeciduous,
  Settings as SettingsIcon,
  FileSpreadsheet
} from "lucide-react";

// Pages
import Dashboard from "@/pages/Dashboard";
import JobSearch from "@/pages/JobSearch";
import Companies from "@/pages/Companies";
import DecisionMakers from "@/pages/DecisionMakers";
import EmailGenerator from "@/pages/EmailGenerator";
import LeadsCRM from "@/pages/LeadsCRM";
import Settings from "@/pages/Settings";
import OldDataManager from "@/pages/OldDataManager";

const navItems = [
  { path: "/", icon: LayoutDashboard, label: "Dashboard" },
  { path: "/jobs", icon: Search, label: "Job Search" },
  { path: "/companies", icon: Building2, label: "Companies" },
  { path: "/decision-makers", icon: Users, label: "Decision Makers" },
  { path: "/emails", icon: Mail, label: "Email Generator" },
  { path: "/leads", icon: Database, label: "Leads CRM" },
  { path: "/old-data", icon: FileSpreadsheet, label: "Old Data" },
];

function Sidebar() {
  const location = useLocation();
  
  return (
    <aside className="sidebar" data-testid="sidebar">
      <div className="sidebar-logo">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-primary flex items-center justify-center">
            <TreeDeciduous className="w-6 h-6 text-primary-foreground" />
          </div>
          <div>
            <h1 className="font-semibold text-base" style={{ fontFamily: 'Outfit, sans-serif' }}>
              Oak Tree
            </h1>
            <p className="text-xs text-muted-foreground">Growth Agent</p>
          </div>
        </div>
      </div>
      
      <nav className="sidebar-nav">
        <div className="space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) => 
                `nav-item ${isActive || (item.path === "/" && location.pathname === "/") ? "active" : ""}`
              }
              end={item.path === "/"}
              data-testid={`nav-${item.label.toLowerCase().replace(/\s+/g, '-')}`}
            >
              <item.icon className="w-5 h-5" />
              <span>{item.label}</span>
            </NavLink>
          ))}
        </div>
        
        <div className="mt-8 pt-4 border-t border-border">
          <NavLink
            to="/settings"
            className={({ isActive }) => `nav-item ${isActive ? "active" : ""}`}
            data-testid="nav-settings"
          >
            <SettingsIcon className="w-5 h-5" />
            <span>Settings</span>
          </NavLink>
        </div>
      </nav>
      
      <div className="p-4 border-t border-border">
        <div className="bg-secondary rounded-lg p-3">
          <p className="text-xs font-medium text-secondary-foreground">Configure Integrations</p>
          <p className="text-xs text-muted-foreground mt-1">
            Go to Settings to connect APIs
          </p>
        </div>
      </div>
    </aside>
  );
}

function App() {
  return (
    <BrowserRouter>
      <div className="app-layout">
        <Sidebar />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/jobs" element={<JobSearch />} />
            <Route path="/companies" element={<Companies />} />
            <Route path="/decision-makers" element={<DecisionMakers />} />
            <Route path="/emails" element={<EmailGenerator />} />
            <Route path="/leads" element={<LeadsCRM />} />
            <Route path="/old-data" element={<OldDataManager />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
      </div>
      <Toaster position="bottom-right" />
    </BrowserRouter>
  );
}

export default App;
