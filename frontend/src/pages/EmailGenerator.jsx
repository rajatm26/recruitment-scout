import { useState, useEffect } from "react";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Input } from "@/components/ui/input";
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
  Mail, 
  RefreshCw, 
  Sparkles,
  Send,
  Copy,
  CheckCircle2,
  Clock,
  Eye,
  MessageSquare,
  Flame,
  ThermometerSun,
  Snowflake,
  Edit2,
  Save
} from "lucide-react";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export default function EmailGenerator() {
  const [leads, setLeads] = useState([]);
  const [emails, setEmails] = useState([]);
  const [selectedLead, setSelectedLead] = useState(null);
  const [generatedEmail, setGeneratedEmail] = useState(null);
  const [customPrompt, setCustomPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [editing, setEditing] = useState(false);
  const [editSubject, setEditSubject] = useState("");
  const [editBody, setEditBody] = useState("");
  const [sending, setSending] = useState(false);

  const fetchLeads = async () => {
    try {
      const response = await axios.get(`${API}/leads`);
      setLeads(response.data.leads || []);
    } catch (error) {
      console.error("Failed to fetch leads:", error);
    }
  };

  const fetchEmails = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API}/emails`);
      setEmails(response.data.emails || []);
    } catch (error) {
      console.error("Failed to fetch emails:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLeads();
    fetchEmails();
  }, []);

  const generateEmail = async () => {
    if (!selectedLead) {
      toast.error("Please select a lead first");
      return;
    }
    
    setGenerating(true);
    try {
      const response = await axios.post(`${API}/emails/generate`, {
        lead_id: selectedLead.id,
        custom_prompt: customPrompt || null
      });
      setGeneratedEmail(response.data);
      setEditSubject(response.data.subject);
      setEditBody(response.data.body);
      toast.success("Email generated with AI");
      fetchEmails();
    } catch (error) {
      toast.error("Failed to generate email");
      console.error(error);
    } finally {
      setGenerating(false);
    }
  };

  const sendEmailViaGmail = async (emailId) => {
    setSending(true);
    try {
      await axios.post(`${API}/emails/${emailId}/send`);
      toast.success("Email sent via Gmail!");
      fetchEmails();
      if (generatedEmail?.id === emailId) {
        setGeneratedEmail({ ...generatedEmail, status: "Sent" });
      }
    } catch (error) {
      if (error.response?.status === 400) {
        toast.error("Please connect Gmail in Settings first");
      } else if (error.response?.status === 401) {
        toast.error("Gmail token expired. Please reconnect in Settings.");
      } else {
        toast.error("Failed to send email");
      }
    } finally {
      setSending(false);
    }
  };

  const updateEmail = async () => {
    if (!generatedEmail) return;
    
    try {
      await axios.put(`${API}/emails/${generatedEmail.id}`, {
        subject: editSubject,
        body: editBody
      });
      setGeneratedEmail({ ...generatedEmail, subject: editSubject, body: editBody });
      setEditing(false);
      toast.success("Email updated");
      fetchEmails();
    } catch (error) {
      toast.error("Failed to update email");
    }
  };

  const markAsSent = async (emailId) => {
    try {
      await axios.put(`${API}/emails/${emailId}/status?status=Sent`);
      toast.success("Marked as sent");
      fetchEmails();
      if (generatedEmail?.id === emailId) {
        setGeneratedEmail({ ...generatedEmail, status: "Sent" });
      }
    } catch (error) {
      toast.error("Failed to update status");
    }
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    toast.success("Copied to clipboard");
  };

  const LeadScoreBadge = ({ score }) => {
    const config = {
      Hot: { icon: Flame, class: "hot", color: "text-orange-500" },
      Warm: { icon: ThermometerSun, class: "warm", color: "text-yellow-600" },
      Cold: { icon: Snowflake, class: "cold", color: "text-sky-500" },
    };
    const { icon: Icon, class: className, color } = config[score] || config.Warm;
    
    return (
      <span className={`score-badge ${className}`}>
        <Icon className={`w-3 h-3 ${color}`} />
        {score}
      </span>
    );
  };

  const statusConfig = {
    Draft: { icon: Clock, class: "new" },
    Sent: { icon: Send, class: "contacted" },
    Opened: { icon: Eye, class: "contacted" },
    Replied: { icon: MessageSquare, class: "responded" },
  };

  return (
    <div className="page-content">
      <div className="page-header mb-6 -mx-8 -mt-8 px-8 pt-6 pb-4 bg-white border-b border-border">
        <h1 className="page-title" data-testid="email-generator-title">Email Generator</h1>
        <p className="page-subtitle">
          AI-powered personalized outreach emails (GPT-5.2)
        </p>
      </div>

      <div className="split-layout">
        {/* Left Panel - Email Generation */}
        <div className="space-y-6">
          {/* Lead Selection */}
          <div className="bg-white border border-border rounded-xl p-6">
            <h3 className="font-semibold mb-4" style={{ fontFamily: 'Outfit, sans-serif' }}>
              1. Select Lead
            </h3>
            
            <Select 
              value={selectedLead?.id || ""} 
              onValueChange={(id) => setSelectedLead(leads.find(l => l.id === id))}
            >
              <SelectTrigger data-testid="select-lead">
                <SelectValue placeholder="Choose a lead to email..." />
              </SelectTrigger>
              <SelectContent>
                {leads.map(lead => (
                  <SelectItem key={lead.id} value={lead.id}>
                    <div className="flex items-center gap-2">
                      <span>{lead.decision_maker_name}</span>
                      <span className="text-muted-foreground">@ {lead.company_name}</span>
                    </div>
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>

            {selectedLead && (
              <div className="mt-4 p-4 bg-muted/50 rounded-lg space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-medium">{selectedLead.decision_maker_name}</span>
                  <LeadScoreBadge score={selectedLead.lead_score} />
                </div>
                <p className="text-sm text-muted-foreground">{selectedLead.role} at {selectedLead.company_name}</p>
                <p className="text-sm text-muted-foreground">Hiring: {selectedLead.job_hiring_for}</p>
                <div className="tech-tags mt-2">
                  {selectedLead.tech_stack?.slice(0, 4).map(tech => (
                    <span key={tech} className="tech-tag">{tech}</span>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Custom Prompt */}
          <div className="bg-white border border-border rounded-xl p-6">
            <h3 className="font-semibold mb-4" style={{ fontFamily: 'Outfit, sans-serif' }}>
              2. Custom Instructions (Optional)
            </h3>
            <Textarea
              placeholder="Add any specific angle or context for the AI to consider..."
              value={customPrompt}
              onChange={(e) => setCustomPrompt(e.target.value)}
              rows={3}
              data-testid="custom-prompt"
            />
          </div>

          {/* Generate Button */}
          <Button 
            onClick={generateEmail} 
            disabled={generating || !selectedLead}
            className="w-full gap-2"
            size="lg"
            data-testid="generate-email-btn"
          >
            {generating ? (
              <RefreshCw className="w-4 h-4 animate-spin" />
            ) : (
              <Sparkles className="w-4 h-4" />
            )}
            {generating ? "Generating with AI..." : "Generate Email"}
          </Button>
        </div>

        {/* Right Panel - Email Preview */}
        <div className="space-y-6">
          <div className="email-preview">
            <div className="email-header">
              <div className="flex items-center justify-between">
                <h3 className="font-semibold" style={{ fontFamily: 'Outfit, sans-serif' }}>
                  Email Preview
                </h3>
                {generatedEmail && (
                  <div className="flex items-center gap-2">
                    {editing ? (
                      <Button variant="ghost" size="sm" onClick={updateEmail}>
                        <Save className="w-4 h-4 mr-1" />
                        Save
                      </Button>
                    ) : (
                      <Button variant="ghost" size="sm" onClick={() => setEditing(true)}>
                        <Edit2 className="w-4 h-4 mr-1" />
                        Edit
                      </Button>
                    )}
                    <Button 
                      variant="ghost" 
                      size="sm"
                      onClick={() => copyToClipboard(`Subject: ${generatedEmail.subject}\n\n${generatedEmail.body}`)}
                    >
                      <Copy className="w-4 h-4" />
                    </Button>
                  </div>
                )}
              </div>
              
              {generatedEmail && (
                <div className="mt-3 space-y-2">
                  <div className="flex items-center gap-2 text-sm">
                    <span className="text-muted-foreground">To:</span>
                    <span>{generatedEmail.to_name} ({generatedEmail.to_email})</span>
                  </div>
                  {editing ? (
                    <Input
                      value={editSubject}
                      onChange={(e) => setEditSubject(e.target.value)}
                      className="mt-2"
                      data-testid="edit-subject"
                    />
                  ) : (
                    <div className="flex items-center gap-2 text-sm">
                      <span className="text-muted-foreground">Subject:</span>
                      <span className="font-medium">{generatedEmail.subject}</span>
                    </div>
                  )}
                </div>
              )}
            </div>
            
            <div className="email-body">
              {!generatedEmail ? (
                <div className="text-center py-12 text-muted-foreground">
                  <Mail className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Select a lead and generate an email</p>
                  <p className="text-sm mt-1">AI will personalize based on job & company data</p>
                </div>
              ) : editing ? (
                <Textarea
                  value={editBody}
                  onChange={(e) => setEditBody(e.target.value)}
                  rows={12}
                  className="w-full"
                  data-testid="edit-body"
                />
              ) : (
                <div className="whitespace-pre-wrap">{generatedEmail.body}</div>
              )}
            </div>
            
            {generatedEmail && !editing && (
              <div className="p-4 border-t border-border flex items-center justify-between">
                <span className={`status-badge ${statusConfig[generatedEmail.status]?.class || 'new'}`}>
                  {generatedEmail.status}
                </span>
                {generatedEmail.status === "Draft" && (
                  <div className="flex items-center gap-2">
                    <Button 
                      variant="outline"
                      onClick={() => markAsSent(generatedEmail.id)}
                      className="gap-2"
                      data-testid="mark-sent-btn"
                    >
                      <CheckCircle2 className="w-4 h-4" />
                      Mark as Sent
                    </Button>
                    <Button 
                      onClick={() => sendEmailViaGmail(generatedEmail.id)}
                      disabled={sending}
                      className="gap-2"
                      data-testid="send-gmail-btn"
                    >
                      {sending ? (
                        <RefreshCw className="w-4 h-4 animate-spin" />
                      ) : (
                        <Send className="w-4 h-4" />
                      )}
                      {sending ? "Sending..." : "Send via Gmail"}
                    </Button>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Recent Emails */}
      <div className="mt-8">
        <div className="table-container">
          <div className="table-header">
            <h3 className="table-title">Recent Emails ({emails.length})</h3>
            <Button variant="ghost" size="sm" onClick={fetchEmails} disabled={loading}>
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            </Button>
          </div>

          {emails.length === 0 ? (
            <div className="empty-state py-8">
              <Mail className="w-10 h-10 text-muted-foreground mb-3" />
              <p className="text-muted-foreground">No emails generated yet</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <Table className="data-table">
                <TableHeader>
                  <TableRow>
                    <TableHead>Recipient</TableHead>
                    <TableHead>Company</TableHead>
                    <TableHead className="w-[300px]">Subject</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead className="text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {emails.slice(0, 10).map((email) => (
                    <TableRow key={email.id} className="animate-fade-in">
                      <TableCell>
                        <span className="font-medium">{email.to_name}</span>
                      </TableCell>
                      <TableCell>{email.company_name}</TableCell>
                      <TableCell>
                        <span className="text-sm truncate block max-w-[280px]">
                          {email.subject}
                        </span>
                      </TableCell>
                      <TableCell>
                        <span className={`status-badge ${statusConfig[email.status]?.class || 'new'}`}>
                          {statusConfig[email.status]?.icon && (
                            <span className="mr-1">
                              {(() => {
                                const Icon = statusConfig[email.status].icon;
                                return <Icon className="w-3 h-3 inline" />;
                              })()}
                            </span>
                          )}
                          {email.status}
                        </span>
                      </TableCell>
                      <TableCell className="text-right">
                        <div className="flex items-center justify-end gap-2">
                          <Button 
                            variant="ghost" 
                            size="sm"
                            onClick={() => {
                              setGeneratedEmail(email);
                              setEditSubject(email.subject);
                              setEditBody(email.body);
                            }}
                          >
                            <Eye className="w-4 h-4" />
                          </Button>
                          {email.status === "Draft" && (
                            <Button 
                              variant="ghost" 
                              size="sm"
                              onClick={() => markAsSent(email.id)}
                            >
                              <Send className="w-4 h-4" />
                            </Button>
                          )}
                        </div>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
