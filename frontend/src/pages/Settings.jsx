import { useState, useEffect } from "react";
import { useSearchParams } from "react-router-dom";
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
  Linkedin,
  Database,
  Sparkles,
  CheckCircle2,
  XCircle,
  ExternalLink,
  RefreshCw,
  Eye,
  EyeOff,
  LogOut,
  Link2
} from "lucide-react";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export default function Settings() {
  const [searchParams] = useSearchParams();
  const [settings, setSettings] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  
  // Form states
  const [apolloKey, setApolloKey] = useState("");
  const [showApolloKey, setShowApolloKey] = useState(false);
  const [googleClientId, setGoogleClientId] = useState("");
  const [googleClientSecret, setGoogleClientSecret] = useState("");
  const [showGoogleSecret, setShowGoogleSecret] = useState(false);
  const [linkedinClientId, setLinkedinClientId] = useState("");
  const [linkedinClientSecret, setLinkedinClientSecret] = useState("");
  const [showLinkedinSecret, setShowLinkedinSecret] = useState(false);

  const fetchSettings = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API}/settings`);
      setSettings(response.data);
    } catch (error) {
      console.error("Failed to fetch settings:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSettings();
    
    // Check for OAuth callback results
    if (searchParams.get("gmail_connected") === "true") {
      toast.success("Gmail connected successfully!");
    }
    if (searchParams.get("gmail_error")) {
      toast.error(`Gmail connection failed: ${searchParams.get("gmail_error")}`);
    }
    if (searchParams.get("linkedin_connected") === "true") {
      toast.success("LinkedIn connected successfully!");
    }
    if (searchParams.get("linkedin_error")) {
      toast.error(`LinkedIn connection failed: ${searchParams.get("linkedin_error")}`);
    }
  }, [searchParams]);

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

  const saveGoogleCredentials = async () => {
    if (!googleClientId.trim() || !googleClientSecret.trim()) {
      toast.error("Please enter both Google Client ID and Secret");
      return;
    }
    
    setSaving(true);
    try {
      await axios.post(`${API}/settings`, { 
        google_client_id: googleClientId,
        google_client_secret: googleClientSecret 
      });
      toast.success("Google credentials saved!");
      setGoogleClientId("");
      setGoogleClientSecret("");
      fetchSettings();
    } catch (error) {
      toast.error("Failed to save Google credentials");
    } finally {
      setSaving(false);
    }
  };

  const saveLinkedinCredentials = async () => {
    if (!linkedinClientId.trim() || !linkedinClientSecret.trim()) {
      toast.error("Please enter both LinkedIn Client ID and Secret");
      return;
    }
    
    setSaving(true);
    try {
      await axios.post(`${API}/settings`, { 
        linkedin_client_id: linkedinClientId,
        linkedin_client_secret: linkedinClientSecret 
      });
      toast.success("LinkedIn credentials saved!");
      setLinkedinClientId("");
      setLinkedinClientSecret("");
      fetchSettings();
    } catch (error) {
      toast.error("Failed to save LinkedIn credentials");
    } finally {
      setSaving(false);
    }
  };

  const connectGmail = async () => {
    try {
      const response = await axios.get(`${API}/oauth/gmail/login`);
      window.location.href = response.data.auth_url;
    } catch (error) {
      if (error.response?.status === 400) {
        toast.error("Please configure Google credentials first");
      } else {
        toast.error("Failed to initiate Gmail connection");
      }
    }
  };

  const disconnectGmail = async () => {
    try {
      await axios.post(`${API}/oauth/gmail/disconnect`);
      toast.success("Gmail disconnected");
      fetchSettings();
    } catch (error) {
      toast.error("Failed to disconnect Gmail");
    }
  };

  const connectLinkedin = async () => {
    try {
      const response = await axios.get(`${API}/oauth/linkedin/login`);
      window.location.href = response.data.auth_url;
    } catch (error) {
      if (error.response?.status === 400) {
        toast.error("Please configure LinkedIn credentials first");
      } else {
        toast.error("Failed to initiate LinkedIn connection");
      }
    }
  };

  const disconnectLinkedin = async () => {
    try {
      await axios.post(`${API}/oauth/linkedin/disconnect`);
      toast.success("LinkedIn disconnected");
      fetchSettings();
    } catch (error) {
      toast.error("Failed to disconnect LinkedIn");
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
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <ExternalLink className="w-4 h-4" />
              <a 
                href="https://app.apollo.io/#/settings/integrations/api" 
                target="_blank" 
                rel="noopener noreferrer"
                className="hover:text-primary underline"
              >
                Get your API key from Apollo Dashboard
              </a>
            </div>
          </CardContent>
        </Card>

        {/* Gmail */}
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-red-100 flex items-center justify-center">
                  <Mail className="w-5 h-5 text-red-600" />
                </div>
                <div>
                  <CardTitle className="text-lg">Gmail</CardTitle>
                  <CardDescription>Send emails from your Gmail account</CardDescription>
                </div>
              </div>
              <StatusBadge 
                connected={settings?.gmail?.connected} 
                label={settings?.gmail?.connected ? `Connected: ${settings.gmail.email}` : "Not Connected"} 
              />
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            {!settings?.gmail?.configured && (
              <>
                <p className="text-sm text-muted-foreground mb-4">
                  First, configure your Google OAuth credentials from Google Cloud Console:
                </p>
                <div className="space-y-3">
                  <div className="space-y-2">
                    <Label htmlFor="google-client-id">Google Client ID</Label>
                    <Input
                      id="google-client-id"
                      placeholder="Your Google OAuth Client ID"
                      value={googleClientId}
                      onChange={(e) => setGoogleClientId(e.target.value)}
                      data-testid="google-client-id-input"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="google-client-secret">Google Client Secret</Label>
                    <div className="relative">
                      <Input
                        id="google-client-secret"
                        type={showGoogleSecret ? "text" : "password"}
                        placeholder="Your Google OAuth Client Secret"
                        value={googleClientSecret}
                        onChange={(e) => setGoogleClientSecret(e.target.value)}
                        data-testid="google-client-secret-input"
                      />
                      <button
                        type="button"
                        onClick={() => setShowGoogleSecret(!showGoogleSecret)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
                      >
                        {showGoogleSecret ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </button>
                    </div>
                  </div>
                  <Button onClick={saveGoogleCredentials} disabled={saving} className="w-full">
                    {saving ? <RefreshCw className="w-4 h-4 animate-spin mr-2" /> : null}
                    Save Google Credentials
                  </Button>
                </div>
                <Separator className="my-4" />
              </>
            )}
            
            {settings?.gmail?.configured && (
              <div className="flex gap-2">
                {settings?.gmail?.connected ? (
                  <Button variant="outline" onClick={disconnectGmail} className="gap-2" data-testid="disconnect-gmail-btn">
                    <LogOut className="w-4 h-4" />
                    Disconnect Gmail
                  </Button>
                ) : (
                  <Button onClick={connectGmail} className="gap-2" data-testid="connect-gmail-btn">
                    <Link2 className="w-4 h-4" />
                    Connect Gmail Account
                  </Button>
                )}
              </div>
            )}
            
            <div className="p-3 bg-muted/50 rounded-lg text-sm">
              <p className="font-medium mb-1">Setup Instructions:</p>
              <ol className="list-decimal list-inside text-muted-foreground space-y-1">
                <li>Go to <a href="https://console.cloud.google.com" target="_blank" rel="noopener noreferrer" className="text-primary underline">Google Cloud Console</a></li>
                <li>Create a project and enable Gmail API</li>
                <li>Configure OAuth consent screen (External)</li>
                <li>Create OAuth 2.0 credentials (Web application)</li>
                <li>Add redirect URI: <code className="bg-muted px-1 rounded">{process.env.REACT_APP_BACKEND_URL}/api/oauth/gmail/callback</code></li>
              </ol>
            </div>
          </CardContent>
        </Card>

        {/* LinkedIn */}
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-blue-100 flex items-center justify-center">
                  <Linkedin className="w-5 h-5 text-blue-600" />
                </div>
                <div>
                  <CardTitle className="text-lg">LinkedIn</CardTitle>
                  <CardDescription>Access job postings and profiles</CardDescription>
                </div>
              </div>
              <StatusBadge 
                connected={settings?.linkedin?.connected} 
                label={settings?.linkedin?.connected ? `Connected: ${settings.linkedin.profile_name}` : "Not Connected"} 
              />
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            {!settings?.linkedin?.configured && (
              <>
                <p className="text-sm text-muted-foreground mb-4">
                  Configure your LinkedIn OAuth credentials from LinkedIn Developer Portal:
                </p>
                <div className="space-y-3">
                  <div className="space-y-2">
                    <Label htmlFor="linkedin-client-id">LinkedIn Client ID</Label>
                    <Input
                      id="linkedin-client-id"
                      placeholder="Your LinkedIn App Client ID"
                      value={linkedinClientId}
                      onChange={(e) => setLinkedinClientId(e.target.value)}
                      data-testid="linkedin-client-id-input"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="linkedin-client-secret">LinkedIn Client Secret</Label>
                    <div className="relative">
                      <Input
                        id="linkedin-client-secret"
                        type={showLinkedinSecret ? "text" : "password"}
                        placeholder="Your LinkedIn App Client Secret"
                        value={linkedinClientSecret}
                        onChange={(e) => setLinkedinClientSecret(e.target.value)}
                        data-testid="linkedin-client-secret-input"
                      />
                      <button
                        type="button"
                        onClick={() => setShowLinkedinSecret(!showLinkedinSecret)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
                      >
                        {showLinkedinSecret ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </button>
                    </div>
                  </div>
                  <Button onClick={saveLinkedinCredentials} disabled={saving} className="w-full">
                    {saving ? <RefreshCw className="w-4 h-4 animate-spin mr-2" /> : null}
                    Save LinkedIn Credentials
                  </Button>
                </div>
                <Separator className="my-4" />
              </>
            )}
            
            {settings?.linkedin?.configured && (
              <div className="flex gap-2">
                {settings?.linkedin?.connected ? (
                  <Button variant="outline" onClick={disconnectLinkedin} className="gap-2" data-testid="disconnect-linkedin-btn">
                    <LogOut className="w-4 h-4" />
                    Disconnect LinkedIn
                  </Button>
                ) : (
                  <Button onClick={connectLinkedin} className="gap-2" data-testid="connect-linkedin-btn">
                    <Link2 className="w-4 h-4" />
                    Connect LinkedIn Account
                  </Button>
                )}
              </div>
            )}
            
            <div className="p-3 bg-muted/50 rounded-lg text-sm">
              <p className="font-medium mb-1">Setup Instructions:</p>
              <ol className="list-decimal list-inside text-muted-foreground space-y-1">
                <li>Go to <a href="https://www.linkedin.com/developers/apps" target="_blank" rel="noopener noreferrer" className="text-primary underline">LinkedIn Developer Portal</a></li>
                <li>Create a new app</li>
                <li>Add OAuth 2.0 redirect URL: <code className="bg-muted px-1 rounded">{process.env.REACT_APP_BACKEND_URL}/api/oauth/linkedin/callback</code></li>
                <li>Request access to Sign In with LinkedIn using OpenID Connect</li>
              </ol>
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
