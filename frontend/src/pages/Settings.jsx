import { useState, useEffect } from "react";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import {
  Settings as SettingsIcon,
  Mail,
  Search,
  Database,
  Sparkles,
  CheckCircle2,
  XCircle,
  RefreshCw,
  Eye,
  EyeOff,
  Globe,
  Zap
} from "lucide-react";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export default function Settings() {
  const [settings, setSettings] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  
  // Form states
  const [apolloKey, setApolloKey] = useState("");
  const [showApolloKey, setShowApolloKey] = useState(false);
  const [smtpEmail, setSmtpEmail] = useState("");
  const [smtpPassword, setSmtpPassword] = useState("");
  const [showSmtpPassword, setShowSmtpPassword] = useState(false);
  const [brightdataKey, setBrightdataKey] = useState("");
  const [showBrightdataKey, setShowBrightdataKey] = useState(false);
  const [brightdataZone, setBrightdataZone] = useState("");
  const [serpapiKey, setSerpapiKey] = useState("");
  const [showSerpapiKey, setShowSerpapiKey] = useState(false);

  const fetchSettings = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API}/settings`);
      setSettings(response.data);
      // Pre-fill zone if set
      if (response.data?.brightdata?.zone) {
        setBrightdataZone(response.data.brightdata.zone);
      }
    } catch (error) {
      console.error("Failed to fetch settings:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSettings();
  }, []);

  const saveSerpapiKey = async () => {
    if (!serpapiKey.trim()) {
      toast.error("Please enter SerpApi key");
      return;
    }
    
    setSaving(true);
    try {
      await axios.post(`${API}/settings`, { serpapi_key: serpapiKey });
      toast.success("SerpApi key saved!");
      setSerpapiKey("");
      fetchSettings();
    } catch (error) {
      toast.error("Failed to save SerpApi key");
    } finally {
      setSaving(false);
    }
  };

  const saveApolloKey = async () => {
    if (!apolloKey.trim()) {
      toast.error("Please enter Apollo API key");
      return;
    }
    
    setSaving(true);
    try {
      await axios.post(`${API}/settings`, { apollo_api_key: apolloKey });
      toast.success("Apollo API key saved!");
      setApolloKey("");
      fetchSettings();
    } catch (error) {
      toast.error("Failed to save Apollo API key");
    } finally {
      setSaving(false);
    }
  };

  const saveSmtpCredentials = async () => {
    if (!smtpEmail.trim() || !smtpPassword.trim()) {
      toast.error("Please enter both email and app password");
      return;
    }
    
    setSaving(true);
    try {
      await axios.post(`${API}/settings`, { 
        smtp_email: smtpEmail,
        smtp_password: smtpPassword 
      });
      toast.success("Email credentials saved!");
      setSmtpEmail("");
      setSmtpPassword("");
      fetchSettings();
    } catch (error) {
      toast.error("Failed to save email credentials");
    } finally {
      setSaving(false);
    }
  };

  const saveBrightdataKey = async () => {
    if (!brightdataKey.trim() && !brightdataZone.trim()) {
      toast.error("Please enter Bright Data API key or zone name");
      return;
    }
    
    setSaving(true);
    try {
      const payload = {};
      if (brightdataKey.trim()) {
        payload.brightdata_api_key = brightdataKey;
      }
      if (brightdataZone.trim()) {
        payload.brightdata_zone = brightdataZone;
      }
      await axios.post(`${API}/settings`, payload);
      toast.success("Bright Data settings saved!");
      setBrightdataKey("");
      fetchSettings();
    } catch (error) {
      toast.error("Failed to save Bright Data settings");
    } finally {
      setSaving(false);
    }
  };

  const StatusBadge = ({ connected, label }) => (
    <div className={`flex items-center gap-1.5 px-2 py-1 rounded-full text-xs font-medium ${
      connected 
        ? "bg-green-100 text-green-700" 
        : "bg-gray-100 text-gray-600"
    }`}>
      {connected ? (
        <CheckCircle2 className="w-3.5 h-3.5" />
      ) : (
        <XCircle className="w-3.5 h-3.5" />
      )}
      {label}
    </div>
  );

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
      <div className="page-header mb-8 -mx-8 -mt-8 px-8 pt-6 pb-4 bg-white border-b border-border">
        <h1 className="page-title" data-testid="settings-title">Settings</h1>
        <p className="page-subtitle">Configure your integrations and API keys</p>
      </div>

      <div className="max-w-3xl space-y-6">
        {/* OpenAI Status */}
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center">
                  <Sparkles className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <CardTitle className="text-lg">OpenAI GPT-5.2</CardTitle>
                  <CardDescription>AI-powered email personalization</CardDescription>
                </div>
              </div>
              <StatusBadge connected={settings?.openai?.configured} label={settings?.openai?.configured ? "Connected" : "Not Configured"} />
            </div>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground">
              Using Emergent Universal Key for GPT-5.2 email generation. No additional configuration required.
            </p>
          </CardContent>
        </Card>

        {/* SerpApi - Google Jobs */}
        <Card className="border-2 border-green-200 bg-green-50/30">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-green-100 flex items-center justify-center">
                  <Search className="w-5 h-5 text-green-600" />
                </div>
                <div>
                  <CardTitle className="text-lg">SerpApi - Google Jobs</CardTitle>
                  <CardDescription>Recommended - Fast & Reliable job scraping</CardDescription>
                </div>
              </div>
              <StatusBadge 
                connected={settings?.serpapi?.configured} 
                label={settings?.serpapi?.configured ? "Active" : "Not Configured"} 
              />
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="serpapi-key">API Key</Label>
              <div className="flex gap-2">
                <div className="relative flex-1">
                  <Input
                    id="serpapi-key"
                    type={showSerpapiKey ? "text" : "password"}
                    placeholder={settings?.serpapi?.configured ? "••••••••••••••••" : "Enter your SerpApi key"}
                    value={serpapiKey}
                    onChange={(e) => setSerpapiKey(e.target.value)}
                    data-testid="serpapi-key-input"
                  />
                  <button
                    type="button"
                    onClick={() => setShowSerpapiKey(!showSerpapiKey)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
                  >
                    {showSerpapiKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
                <Button onClick={saveSerpapiKey} disabled={saving} data-testid="save-serpapi-key-btn">
                  {saving ? <RefreshCw className="w-4 h-4 animate-spin" /> : "Save"}
                </Button>
              </div>
            </div>
            <div className="p-3 bg-green-100/50 rounded-lg text-sm">
              <p className="font-medium mb-1 text-green-900">Why SerpApi?</p>
              <ul className="list-disc list-inside text-green-800 space-y-1">
                <li>100 free searches per month</li>
                <li>Aggregates jobs from LinkedIn, Indeed, Glassdoor & more</li>
                <li>Fast, reliable, no rate limits</li>
                <li>Get your key at <a href="https://serpapi.com/manage-api-key" target="_blank" rel="noopener noreferrer" className="text-green-600 underline font-medium">serpapi.com</a></li>
              </ul>
            </div>
            {settings?.serpapi?.configured && (
              <div className="p-3 bg-green-100 border border-green-300 rounded-lg text-sm">
                <p className="text-green-800">
                  <strong>Active:</strong> Job searches will use SerpApi Google Jobs for best results.
                </p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Bright Data SERP API */}
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-orange-100 flex items-center justify-center">
                  <Zap className="w-5 h-5 text-orange-600" />
                </div>
                <div>
                  <CardTitle className="text-lg">Bright Data SERP API</CardTitle>
                  <CardDescription>Professional web scraping service</CardDescription>
                </div>
              </div>
              <StatusBadge 
                connected={settings?.brightdata?.configured} 
                label={settings?.brightdata?.configured ? "Configured" : "Not Configured"} 
              />
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="brightdata-key">API Key</Label>
              <div className="flex gap-2">
                <div className="relative flex-1">
                  <Input
                    id="brightdata-key"
                    type={showBrightdataKey ? "text" : "password"}
                    placeholder={settings?.brightdata?.configured ? "••••••••••••••••" : "Enter your Bright Data API key"}
                    value={brightdataKey}
                    onChange={(e) => setBrightdataKey(e.target.value)}
                    data-testid="brightdata-api-key-input"
                  />
                  <button
                    type="button"
                    onClick={() => setShowBrightdataKey(!showBrightdataKey)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
                  >
                    {showBrightdataKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
              </div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="brightdata-zone">Zone Name (Required)</Label>
              <div className="flex gap-2">
                <Input
                  id="brightdata-zone"
                  type="text"
                  placeholder={settings?.brightdata?.zone || "serp_api"}
                  value={brightdataZone}
                  onChange={(e) => setBrightdataZone(e.target.value)}
                  data-testid="brightdata-zone-input"
                />
                <Button onClick={saveBrightdataKey} disabled={saving} data-testid="save-brightdata-key-btn">
                  {saving ? <RefreshCw className="w-4 h-4 animate-spin" /> : "Save"}
                </Button>
              </div>
              <p className="text-xs text-muted-foreground">
                Current zone: <span className="font-mono">{settings?.brightdata?.zone || "serp_api"}</span>
              </p>
            </div>
            <div className="p-3 bg-muted/50 rounded-lg text-sm">
              <p className="font-medium mb-1">Setup Instructions:</p>
              <ol className="list-decimal list-inside text-muted-foreground space-y-1">
                <li>Go to <a href="https://brightdata.com/cp/zones" target="_blank" rel="noopener noreferrer" className="text-primary underline">Bright Data Zones</a></li>
                <li>Create a new SERP API zone (e.g., "serp_api")</li>
                <li>Go to <a href="https://brightdata.com/cp/api_tokens" target="_blank" rel="noopener noreferrer" className="text-primary underline">API Tokens</a> and create a token</li>
                <li>Enter the zone name and API key above</li>
              </ol>
            </div>
            {settings?.brightdata?.configured && (
              <div className="p-3 bg-green-50 border border-green-200 rounded-lg text-sm">
                <p className="text-green-800">
                  <strong>Status:</strong> Bright Data is active. Job searches will use the SERP API for better results and reliability.
                </p>
              </div>
            )}
            {!settings?.brightdata?.configured && (
              <div className="p-3 bg-amber-50 border border-amber-200 rounded-lg text-sm">
                <p className="text-amber-800">
                  <strong>Note:</strong> Without Bright Data, job scraping uses direct Google Search which may be rate-limited.
                </p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Job Scraping Status */}
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-blue-100 flex items-center justify-center">
                  <Search className="w-5 h-5 text-blue-600" />
                </div>
                <div>
                  <CardTitle className="text-lg">Job Board Scraping</CardTitle>
                  <CardDescription>
                    {settings?.brightdata?.configured 
                      ? "Powered by Bright Data SERP API" 
                      : "Real-time job search via Google"
                    }
                  </CardDescription>
                </div>
              </div>
              <StatusBadge connected={true} label={settings?.job_scraping?.method || "Active"} />
            </div>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground mb-4">
              {settings?.brightdata?.configured 
                ? "Using Bright Data SERP API for reliable, high-volume job scraping with better success rates."
                : "Scrapes job listings from multiple platforms via Google Search. Configure Bright Data above for better results."
              }
            </p>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
              {["LinkedIn Jobs", "Indeed", "Wellfound", "RemoteOK", "remoterocketship", "EuroTechJobs", "TalentHubStaff", "TheirStack"].map(platform => (
                <div key={platform} className="flex items-center gap-2 text-xs bg-muted/50 rounded px-2 py-1.5">
                  <Globe className="w-3 h-3 text-muted-foreground" />
                  <span>{platform}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Apollo.io */}
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-purple-100 flex items-center justify-center">
                  <Database className="w-5 h-5 text-purple-600" />
                </div>
                <div>
                  <CardTitle className="text-lg">Apollo.io</CardTitle>
                  <CardDescription>Decision maker identification & enrichment</CardDescription>
                </div>
              </div>
              <StatusBadge connected={settings?.apollo?.configured} label={settings?.apollo?.configured ? "Configured" : "Not Configured"} />
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="apollo-key">API Key</Label>
              <div className="flex gap-2">
                <div className="relative flex-1">
                  <Input
                    id="apollo-key"
                    type={showApolloKey ? "text" : "password"}
                    placeholder={settings?.apollo?.configured ? "••••••••••••••••" : "Enter your Apollo API key"}
                    value={apolloKey}
                    onChange={(e) => setApolloKey(e.target.value)}
                    data-testid="apollo-api-key-input"
                  />
                  <button
                    type="button"
                    onClick={() => setShowApolloKey(!showApolloKey)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
                  >
                    {showApolloKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
                <Button onClick={saveApolloKey} disabled={saving} data-testid="save-apollo-key-btn">
                  {saving ? <RefreshCw className="w-4 h-4 animate-spin" /> : "Save"}
                </Button>
              </div>
            </div>
            <div className="p-3 bg-muted/50 rounded-lg text-sm">
              <p className="font-medium mb-1">Get your Apollo API key:</p>
              <ol className="list-decimal list-inside text-muted-foreground space-y-1">
                <li>Go to <a href="https://app.apollo.io/#/settings/integrations/api" target="_blank" rel="noopener noreferrer" className="text-primary underline">Apollo Settings</a></li>
                <li>Click "Create New Key"</li>
                <li>Copy and paste the key above</li>
              </ol>
            </div>
          </CardContent>
        </Card>

        {/* Email Sending */}
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-red-100 flex items-center justify-center">
                  <Mail className="w-5 h-5 text-red-600" />
                </div>
                <div>
                  <CardTitle className="text-lg">Email Sending (Gmail SMTP)</CardTitle>
                  <CardDescription>Send emails via your Gmail account</CardDescription>
                </div>
              </div>
              <StatusBadge 
                connected={settings?.email?.configured} 
                label={settings?.email?.configured ? `Using: ${settings.email.email}` : "Not Configured"} 
              />
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-3">
              <div className="space-y-2">
                <Label htmlFor="smtp-email">Gmail Address</Label>
                <Input
                  id="smtp-email"
                  type="email"
                  placeholder={settings?.email?.configured ? settings.email.email : "your.email@gmail.com"}
                  value={smtpEmail}
                  onChange={(e) => setSmtpEmail(e.target.value)}
                  data-testid="smtp-email-input"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="smtp-password">App Password</Label>
                <div className="relative">
                  <Input
                    id="smtp-password"
                    type={showSmtpPassword ? "text" : "password"}
                    placeholder="Your Gmail App Password"
                    value={smtpPassword}
                    onChange={(e) => setSmtpPassword(e.target.value)}
                    data-testid="smtp-password-input"
                  />
                  <button
                    type="button"
                    onClick={() => setShowSmtpPassword(!showSmtpPassword)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
                  >
                    {showSmtpPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
              </div>
              <Button onClick={saveSmtpCredentials} disabled={saving} className="w-full">
                {saving ? <RefreshCw className="w-4 h-4 animate-spin mr-2" /> : null}
                Save Email Credentials
              </Button>
            </div>
            
            <Separator />
            
            <div className="p-3 bg-muted/50 rounded-lg text-sm">
              <p className="font-medium mb-1">Setup Instructions:</p>
              <ol className="list-decimal list-inside text-muted-foreground space-y-1">
                <li>Enable 2-Factor Authentication on your Google Account</li>
                <li>Go to <a href="https://myaccount.google.com/apppasswords" target="_blank" rel="noopener noreferrer" className="text-primary underline">Google App Passwords</a></li>
                <li>Create a new App Password for "Mail"</li>
                <li>Copy the 16-character password and paste above</li>
              </ol>
            </div>
            
            <div className="p-3 bg-amber-50 border border-amber-200 rounded-lg text-sm">
              <p className="text-amber-800">
                <strong>Note:</strong> If not configured, emails will be marked as "Sent" in placeholder mode without actual delivery.
              </p>
            </div>
          </CardContent>
        </Card>

        {/* ICP Criteria Reference */}
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center">
                <SettingsIcon className="w-5 h-5 text-primary" />
              </div>
              <div>
                <CardTitle className="text-lg">ICP Criteria</CardTitle>
                <CardDescription>Ideal Customer Profile settings</CardDescription>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <ul className="text-sm text-muted-foreground space-y-2">
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-primary" />
                Product companies preferred (not service firms)
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-primary" />
                1-200 employees
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-primary" />
                Tech-first organization
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-primary" />
                Hiring remotely
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-primary" />
                Growth or funding signals present
              </li>
            </ul>
            <Separator className="my-4" />
            <div className="flex gap-2">
              <span className="px-3 py-1 bg-primary/10 text-primary rounded-full text-sm">USA</span>
              <span className="px-3 py-1 bg-primary/10 text-primary rounded-full text-sm">UK</span>
              <span className="px-3 py-1 bg-primary/10 text-primary rounded-full text-sm">Germany</span>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
