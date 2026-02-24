import { useState, useEffect, useCallback } from "react";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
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
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { 
  Upload, 
  RefreshCw, 
  Play,
  Pause,
  Database,
  CheckCircle2,
  XCircle,
  Clock,
  AlertTriangle,
  FileSpreadsheet,
  TrendingUp,
  Calendar,
  Zap
} from "lucide-react";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export default function OldDataManager() {
  const [status, setStatus] = useState(null);
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [statusFilter, setStatusFilter] = useState("all");
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);

  const fetchStatus = useCallback(async () => {
    try {
      const response = await axios.get(`${API}/old-data/status`);
      setStatus(response.data);
    } catch (error) {
      console.error("Failed to fetch status:", error);
    }
  }, []);

  const fetchCompanies = useCallback(async () => {
    setLoading(true);
    try {
      const response = await axios.get(
        `${API}/old-data/companies?status=${statusFilter}&page=${currentPage}&limit=50`
      );
      setCompanies(response.data.companies || []);
      setTotalPages(response.data.total_pages || 1);
    } catch (error) {
      console.error("Failed to fetch companies:", error);
    } finally {
      setLoading(false);
    }
  }, [statusFilter, currentPage]);

  useEffect(() => {
    fetchStatus();
    fetchCompanies();
  }, [fetchStatus, fetchCompanies]);

  // Auto-refresh status while processing
  useEffect(() => {
    if (status?.status === "running") {
      const interval = setInterval(fetchStatus, 5000);
      return () => clearInterval(interval);
    }
  }, [status?.status, fetchStatus]);

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    setUploading(true);
    try {
      const response = await axios.post(`${API}/old-data/upload`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      toast.success(
        `Uploaded ${response.data.records_uploaded} records. ${response.data.duplicates_skipped} duplicates skipped.`
      );
      fetchStatus();
      fetchCompanies();
    } catch (error) {
      toast.error(error.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(false);
      e.target.value = "";
    }
  };

  const startProcessing = async () => {
    setProcessing(true);
    try {
      const response = await axios.post(`${API}/old-data/process-batch`);
      toast.success(
        `Processed ${response.data.processed} companies. ${response.data.qualified} qualified, ${response.data.disqualified} disqualified.`
      );
      fetchStatus();
      fetchCompanies();
    } catch (error) {
      toast.error("Processing failed");
    } finally {
      setProcessing(false);
    }
  };

  const updateBatchSize = async (newSize) => {
    try {
      await axios.put(`${API}/old-data/batch-size?new_size=${newSize}`);
      toast.success(`Batch size updated to ${newSize}`);
      fetchStatus();
    } catch (error) {
      toast.error("Failed to update batch size");
    }
  };

  const StatusIcon = ({ status }) => {
    switch (status) {
      case "qualified":
        return <CheckCircle2 className="w-4 h-4 text-green-500" />;
      case "disqualified":
        return <XCircle className="w-4 h-4 text-red-500" />;
      case "pending":
        return <Clock className="w-4 h-4 text-yellow-500" />;
      case "error":
        return <AlertTriangle className="w-4 h-4 text-orange-500" />;
      default:
        return <Clock className="w-4 h-4 text-gray-400" />;
    }
  };

  return (
    <div className="page-content">
      <div className="page-header mb-6 -mx-8 -mt-8 px-8 pt-6 pb-4 bg-white border-b border-border">
        <h1 className="page-title" data-testid="old-data-title">Old Data Manager</h1>
        <p className="page-subtitle">
          Upload and process legacy company data (250k records)
        </p>
      </div>

      {/* Upload Section */}
      <Card className="mb-6">
        <CardHeader className="pb-3">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center">
              <Upload className="w-5 h-5 text-primary" />
            </div>
            <div>
              <CardTitle className="text-lg">Upload Excel File</CardTitle>
              <CardDescription>
                Upload your legacy company database (.xlsx, .xls, or .csv)
              </CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-4">
            <div className="flex-1">
              <label className="flex items-center justify-center w-full h-32 border-2 border-dashed border-border rounded-lg cursor-pointer hover:border-primary/50 transition-colors">
                <div className="text-center">
                  <FileSpreadsheet className="w-8 h-8 mx-auto mb-2 text-muted-foreground" />
                  <p className="text-sm text-muted-foreground">
                    {uploading ? "Uploading..." : "Click to upload Excel file"}
                  </p>
                  <p className="text-xs text-muted-foreground mt-1">
                    Required column: company_name (or company, name, organization)
                  </p>
                </div>
                <input
                  type="file"
                  accept=".xlsx,.xls,.csv"
                  className="hidden"
                  onChange={handleFileUpload}
                  disabled={uploading}
                  data-testid="file-upload-input"
                />
              </label>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Progress Section */}
      {status && status.total_records > 0 && (
        <Card className="mb-6">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-blue-100 flex items-center justify-center">
                  <TrendingUp className="w-5 h-5 text-blue-600" />
                </div>
                <div>
                  <CardTitle className="text-lg">Processing Progress</CardTitle>
                  <CardDescription>
                    {status.status === "running" ? "Processing in progress..." : "Ready to process"}
                  </CardDescription>
                </div>
              </div>
              <Button
                onClick={startProcessing}
                disabled={processing || status.pending === 0}
                className="gap-2"
                data-testid="process-batch-btn"
              >
                {processing ? (
                  <RefreshCw className="w-4 h-4 animate-spin" />
                ) : (
                  <Play className="w-4 h-4" />
                )}
                {processing ? "Processing..." : "Process Batch"}
              </Button>
            </div>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* Progress Bar */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium">
                  {status.processed.toLocaleString()} / {status.total_records.toLocaleString()} processed
                </span>
                <span className="text-sm font-medium">{status.progress_percent}%</span>
              </div>
              <Progress value={status.progress_percent} className="h-3" />
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
              <div className="bg-muted/50 rounded-lg p-3 text-center">
                <p className="text-2xl font-bold text-yellow-600">{status.pending.toLocaleString()}</p>
                <p className="text-xs text-muted-foreground">Pending</p>
              </div>
              <div className="bg-muted/50 rounded-lg p-3 text-center">
                <p className="text-2xl font-bold text-green-600">{status.qualified.toLocaleString()}</p>
                <p className="text-xs text-muted-foreground">Qualified</p>
              </div>
              <div className="bg-muted/50 rounded-lg p-3 text-center">
                <p className="text-2xl font-bold text-red-600">{status.disqualified.toLocaleString()}</p>
                <p className="text-xs text-muted-foreground">Disqualified</p>
              </div>
              <div className="bg-muted/50 rounded-lg p-3 text-center">
                <p className="text-2xl font-bold text-orange-600">{status.errors.toLocaleString()}</p>
                <p className="text-xs text-muted-foreground">Errors</p>
              </div>
              <div className="bg-muted/50 rounded-lg p-3 text-center">
                <p className="text-2xl font-bold text-primary">{status.daily_batch_size.toLocaleString()}</p>
                <p className="text-xs text-muted-foreground">Batch Size</p>
              </div>
            </div>

            {/* ETA and Settings */}
            <div className="flex items-center justify-between p-4 bg-primary/5 rounded-lg">
              <div className="flex items-center gap-6">
                <div className="flex items-center gap-2">
                  <Calendar className="w-4 h-4 text-primary" />
                  <span className="text-sm">
                    <strong>{status.estimated_days_remaining}</strong> days remaining
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <Zap className="w-4 h-4 text-primary" />
                  <span className="text-sm">
                    <strong>{status.avg_processing_time?.toFixed(2) || 0}s</strong> per record
                  </span>
                </div>
                {status.last_processed_at && (
                  <div className="text-sm text-muted-foreground">
                    Last run: {new Date(status.last_processed_at).toLocaleString()}
                  </div>
                )}
              </div>
              <div className="flex items-center gap-2">
                <span className="text-sm">Batch size:</span>
                <Select
                  value={status.daily_batch_size.toString()}
                  onValueChange={(val) => updateBatchSize(parseInt(val))}
                >
                  <SelectTrigger className="w-[120px]">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="100">100</SelectItem>
                    <SelectItem value="250">250</SelectItem>
                    <SelectItem value="500">500</SelectItem>
                    <SelectItem value="1000">1,000</SelectItem>
                    <SelectItem value="2000">2,000</SelectItem>
                    <SelectItem value="5000">5,000</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Companies Table */}
      <div className="table-container">
        <div className="table-header">
          <div className="flex items-center gap-3">
            <h3 className="table-title">
              Old Company Records ({status?.total_records.toLocaleString() || 0})
            </h3>
          </div>
          <div className="flex items-center gap-3">
            <Select value={statusFilter} onValueChange={(val) => { setStatusFilter(val); setCurrentPage(1); }}>
              <SelectTrigger className="w-[150px]" data-testid="filter-status">
                <SelectValue placeholder="Filter status" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All</SelectItem>
                <SelectItem value="pending">Pending</SelectItem>
                <SelectItem value="qualified">Qualified</SelectItem>
                <SelectItem value="disqualified">Disqualified</SelectItem>
                <SelectItem value="error">Errors</SelectItem>
              </SelectContent>
            </Select>
            <Button variant="ghost" size="sm" onClick={fetchCompanies} disabled={loading}>
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            </Button>
          </div>
        </div>

        {companies.length === 0 ? (
          <div className="empty-state">
            <Database className="w-12 h-12 text-muted-foreground mb-4" />
            <p className="text-muted-foreground">No old data uploaded yet</p>
            <p className="text-sm text-muted-foreground mt-1">
              Upload an Excel file to get started
            </p>
          </div>
        ) : (
          <>
            <div className="overflow-x-auto">
              <Table className="data-table">
                <TableHeader>
                  <TableRow>
                    <TableHead className="w-[50px]">Status</TableHead>
                    <TableHead className="w-[200px]">Company</TableHead>
                    <TableHead>Location</TableHead>
                    <TableHead>Industry</TableHead>
                    <TableHead>Size</TableHead>
                    <TableHead>Hiring</TableHead>
                    <TableHead>ICP</TableHead>
                    <TableHead className="w-[300px]">Qualification Reason</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {companies.map((company) => (
                    <TableRow key={company.id} className="animate-fade-in">
                      <TableCell>
                        <StatusIcon status={company.status} />
                      </TableCell>
                      <TableCell>
                        <div>
                          <p className="font-medium">{company.company_name}</p>
                          {company.website && (
                            <a
                              href={company.website.startsWith('http') ? company.website : `https://${company.website}`}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="text-xs text-primary hover:underline"
                            >
                              {company.website}
                            </a>
                          )}
                        </div>
                      </TableCell>
                      <TableCell>
                        <span className="text-sm">{company.location || "N/A"}</span>
                        {company.country && (
                          <span className={`ml-2 text-xs px-1.5 py-0.5 rounded ${
                            ["USA", "UK", "Germany"].includes(company.country)
                              ? "bg-green-100 text-green-700"
                              : "bg-gray-100 text-gray-600"
                          }`}>
                            {company.country}
                          </span>
                        )}
                      </TableCell>
                      <TableCell>
                        <span className="text-sm">{company.industry || "N/A"}</span>
                      </TableCell>
                      <TableCell>
                        <span className="text-sm">{company.company_size || "N/A"}</span>
                      </TableCell>
                      <TableCell>
                        {company.is_hiring ? (
                          <span className="text-xs px-2 py-1 bg-green-100 text-green-700 rounded">
                            Yes
                          </span>
                        ) : (
                          <span className="text-xs px-2 py-1 bg-gray-100 text-gray-600 rounded">
                            No
                          </span>
                        )}
                      </TableCell>
                      <TableCell>
                        {company.fits_icp ? (
                          <span className="text-xs px-2 py-1 bg-green-100 text-green-700 rounded">
                            Fits
                          </span>
                        ) : (
                          <span className="text-xs px-2 py-1 bg-gray-100 text-gray-600 rounded">
                            No
                          </span>
                        )}
                      </TableCell>
                      <TableCell>
                        <p className={`text-xs ${
                          company.status === "qualified" ? "text-green-700 font-medium" : "text-muted-foreground"
                        }`}>
                          {company.qualification_reason || "Pending processing"}
                        </p>
                        {company.hiring_signals?.length > 0 && (
                          <div className="flex flex-wrap gap-1 mt-1">
                            {company.hiring_signals.slice(0, 3).map((signal, idx) => (
                              <span key={idx} className="text-xs bg-blue-100 text-blue-700 px-1 rounded">
                                {signal}
                              </span>
                            ))}
                          </div>
                        )}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>

            {/* Pagination */}
            <div className="flex items-center justify-between p-4 border-t border-border">
              <span className="text-sm text-muted-foreground">
                Page {currentPage} of {totalPages}
              </span>
              <div className="flex items-center gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                  disabled={currentPage === 1}
                >
                  Previous
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                  disabled={currentPage === totalPages}
                >
                  Next
                </Button>
              </div>
            </div>
          </>
        )}
      </div>

      {/* Info Banner */}
      <div className="mt-6 p-4 bg-amber-50 border border-amber-200 rounded-xl">
        <p className="text-sm text-amber-800">
          <strong>How it works:</strong> Each company is checked via Google Search for hiring signals 
          and matched against ICP criteria (USA/UK/Germany, 1-200 employees, product company). 
          Qualified companies are automatically added to your Leads with "OLD DATA" remarks.
          Batch size auto-adjusts based on processing performance.
        </p>
      </div>
    </div>
  );
}
