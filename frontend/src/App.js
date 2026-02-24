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
  Settings as SettingsIcon
} from "lucide-react";

// Pages
import Dashboard from "@/pages/Dashboard";
import JobSearch from "@/pages/JobSearch";
import Companies from "@/pages/Companies";
import DecisionMakers from "@/pages/DecisionMakers";
import EmailGenerator from "@/pages/EmailGenerator";
import LeadsCRM from "@/pages/LeadsCRM";
import Settings from "@/pages/Settings";

const navItems = [
  { path: "/", icon: LayoutDashboard, label: "Dashboard" },
  { path: "/jobs", icon: Search, label: "Job Search" },
  { path: "/companies", icon: Building2, label: "Companies" },
  { path: "/decision-makers", icon: Users, label: "Decision Makers" },
  { path: "/emails", icon: Mail, label: "Email Generator" },
  { path: "/leads", icon: Database, label: "Leads CRM" },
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
            <Settings className="w-5 h-5" />
            <span>Settings</span>
          </NavLink>
        </div>
      </nav>
      
      <div className="p-4 border-t border-border">
        <div className="bg-secondary rounded-lg p-3">
          <p className="text-xs font-medium text-secondary-foreground">Demo Mode</p>
          <p className="text-xs text-muted-foreground mt-1">
            Using simulated data
          </p>
        </div>
      </div>
    </aside>
  );
}

function SettingsPage() {
  return (
    <div className="page-content">
      <div className="page-header mb-6 -mx-8 -mt-8 px-8 pt-6 pb-4 bg-white border-b border-border">
        <h1 className="page-title">Settings</h1>
        <p className="page-subtitle">Configure your growth agent</p>
      </div>
      
      <div className="max-w-2xl">
        <div className="bg-white border border-border rounded-xl p-6 space-y-6">
          <div>
            <h3 className="font-semibold mb-2" style={{ fontFamily: 'Outfit, sans-serif' }}>
              Integration Status
            </h3>
            <div className="space-y-3">
              <div className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
                <span className="text-sm">OpenAI GPT-5.2</span>
                <span className="text-xs px-2 py-1 bg-green-100 text-green-700 rounded">Connected</span>
              </div>
              <div className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
                <span className="text-sm">Apollo (Demo)</span>
                <span className="text-xs px-2 py-1 bg-yellow-100 text-yellow-700 rounded">Simulated</span>
              </div>
              <div className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
                <span className="text-sm">Gmail SMTP</span>
                <span className="text-xs px-2 py-1 bg-gray-100 text-gray-700 rounded">Not Configured</span>
              </div>
            </div>
          </div>
          
          <div>
            <h3 className="font-semibold mb-2" style={{ fontFamily: 'Outfit, sans-serif' }}>
              ICP Criteria
            </h3>
            <ul className="text-sm text-muted-foreground space-y-1">
              <li>• Product companies preferred</li>
              <li>• 1-200 employees</li>
              <li>• Tech-first organization</li>
              <li>• Hiring remotely</li>
              <li>• Growth or funding signals present</li>
            </ul>
          </div>
          
          <div>
            <h3 className="font-semibold mb-2" style={{ fontFamily: 'Outfit, sans-serif' }}>
              Target Regions
            </h3>
            <div className="flex gap-2">
              <span className="px-3 py-1 bg-primary/10 text-primary rounded-full text-sm">USA</span>
              <span className="px-3 py-1 bg-primary/10 text-primary rounded-full text-sm">UK</span>
              <span className="px-3 py-1 bg-primary/10 text-primary rounded-full text-sm">Germany</span>
            </div>
          </div>
        </div>
      </div>
    </div>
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
            <Route path="/settings" element={<SettingsPage />} />
          </Routes>
        </main>
      </div>
      <Toaster position="bottom-right" />
    </BrowserRouter>
  );
}

export default App;
