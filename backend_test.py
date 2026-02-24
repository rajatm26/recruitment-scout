#!/usr/bin/env python3

import requests
import json
import sys
import time
from datetime import datetime

class AIGrowthAgentTester:
    def __init__(self, base_url="https://oak-outreach-engine.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json'})
        
        self.tests_run = 0
        self.tests_passed = 0
        self.lead_ids = []
        self.email_ids = []
        
    def log(self, message):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")

    def run_test(self, name, method, endpoint, expected_status=200, data=None, params=None):
        """Run a single API test"""
        url = f"{self.base_url}{endpoint}"
        
        self.tests_run += 1
        self.log(f"🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = self.session.get(url, params=params)
            elif method == 'POST':
                response = self.session.post(url, json=data, params=params)
            elif method == 'PUT':
                response = self.session.put(url, json=data, params=params)
            elif method == 'DELETE':
                response = self.session.delete(url, params=params)

            success = response.status_code == expected_status
            
            if success:
                self.tests_passed += 1
                self.log(f"✅ {name} - Status: {response.status_code}")
                try:
                    return True, response.json() if response.content else {}
                except:
                    return True, {}
            else:
                self.log(f"❌ {name} - Expected {expected_status}, got {response.status_code}")
                self.log(f"   Response: {response.text[:200]}...")
                return False, {}

        except Exception as e:
            self.log(f"❌ {name} - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API", "GET", "/")

    def test_dashboard_stats(self):
        """Test dashboard statistics endpoint"""
        return self.run_test("Dashboard Stats", "GET", "/dashboard/stats")

    def test_job_search_workflow(self):
        """Test complete job search workflow"""
        self.log("\n📋 Testing Job Search Workflow...")
        
        # 1. Test job search with filters
        search_params = {
            'countries': ['USA', 'UK'],
            'company_size': 'all',
            'count': 20
        }
        
        success, response = self.run_test(
            "Job Search", "POST", "/jobs/search", 
            data=None, params=search_params
        )
        
        if success and 'jobs' in response:
            job_count = len(response.get('jobs', []))
            self.log(f"   Found {job_count} job listings")
            
            # 2. Test get all jobs
            success, get_response = self.run_test("Get All Jobs", "GET", "/jobs")
            if success:
                stored_jobs = len(get_response.get('jobs', []))
                self.log(f"   Retrieved {stored_jobs} stored jobs")
                return True
        
        return False

    def test_company_qualification(self):
        """Test company qualification workflow"""
        self.log("\n🏢 Testing Company Qualification...")
        
        # 1. Qualify companies from jobs
        success, response = self.run_test("Qualify Companies", "POST", "/companies/qualify")
        
        if success:
            qualified = response.get('qualified_count', 0)
            total = response.get('total', 0)
            self.log(f"   Qualified {qualified} out of {total} companies")
            
            # 2. Test get companies
            success, get_response = self.run_test("Get Companies", "GET", "/companies")
            if success:
                companies = get_response.get('companies', [])
                self.log(f"   Retrieved {len(companies)} companies")
                
                # 3. Test status filter
                success, filtered = self.run_test(
                    "Filter Qualified Companies", "GET", 
                    "/companies", params={'status': 'Qualified'}
                )
                if success:
                    filtered_count = len(filtered.get('companies', []))
                    self.log(f"   Found {filtered_count} qualified companies")
                    return True
        
        return False

    def test_decision_makers(self):
        """Test decision maker identification"""
        self.log("\n👥 Testing Decision Maker Identification...")
        
        # 1. Identify decision makers
        success, response = self.run_test("Identify Decision Makers", "POST", "/decision-makers/identify")
        
        if success:
            total_dms = response.get('total', 0)
            verified = response.get('verified_count', 0)
            self.log(f"   Found {total_dms} decision makers ({verified} verified)")
            
            # 2. Test get decision makers
            success, get_response = self.run_test("Get Decision Makers", "GET", "/decision-makers")
            if success:
                dms = get_response.get('decision_makers', [])
                self.log(f"   Retrieved {len(dms)} decision makers")
                
                # 3. Test verified filter
                success, verified_dms = self.run_test(
                    "Get Verified DMs", "GET", 
                    "/decision-makers", params={'verified_only': True}
                )
                if success:
                    verified_count = len(verified_dms.get('decision_makers', []))
                    self.log(f"   Found {verified_count} verified decision makers")
                    return True
        
        return False

    def test_leads_generation(self):
        """Test lead generation"""
        self.log("\n🎯 Testing Lead Generation...")
        
        # 1. Generate leads
        success, response = self.run_test("Generate Leads", "POST", "/leads/generate")
        
        if success:
            lead_count = response.get('total', 0)
            self.log(f"   Generated {lead_count} leads")
            
            # 2. Test get leads
            success, get_response = self.run_test("Get Leads", "GET", "/leads")
            if success:
                leads = get_response.get('leads', [])
                self.lead_ids = [lead['id'] for lead in leads[:3]]  # Store first 3 for testing
                self.log(f"   Retrieved {len(leads)} leads")
                
                # 3. Test lead filters
                success, hot_leads = self.run_test(
                    "Filter Hot Leads", "GET", 
                    "/leads", params={'score': 'Hot'}
                )
                if success:
                    hot_count = len(hot_leads.get('leads', []))
                    self.log(f"   Found {hot_count} hot leads")
                    return True
        
        return False

    def test_lead_updates(self):
        """Test lead score and status updates"""
        if not self.lead_ids:
            self.log("⚠️  Skipping lead updates - no leads available")
            return True
            
        self.log("\n📝 Testing Lead Updates...")
        
        lead_id = self.lead_ids[0]
        
        # Test score update
        success, _ = self.run_test(
            "Update Lead Score", "PUT", 
            f"/leads/{lead_id}/score", params={'score': 'Hot'}
        )
        
        if success:
            # Test status update
            success, _ = self.run_test(
                "Update Lead Status", "PUT", 
                f"/leads/{lead_id}/status", params={'status': 'Contacted'}
            )
            return success
        
        return False

    def test_email_generation(self):
        """Test AI email generation"""
        if not self.lead_ids:
            self.log("⚠️  Skipping email generation - no leads available")
            return True
            
        self.log("\n📧 Testing AI Email Generation...")
        
        lead_id = self.lead_ids[0]
        
        # Generate email with AI
        email_data = {
            "lead_id": lead_id,
            "custom_prompt": "Focus on remote work benefits and quick hiring"
        }
        
        success, response = self.run_test(
            "Generate AI Email", "POST", "/emails/generate", 
            data=email_data
        )
        
        if success and 'id' in response:
            email_id = response['id']
            self.email_ids.append(email_id)
            self.log(f"   Generated email with subject: {response.get('subject', 'N/A')[:50]}...")
            
            # Test get emails
            success, emails_response = self.run_test("Get All Emails", "GET", "/emails")
            if success:
                email_count = len(emails_response.get('emails', []))
                self.log(f"   Retrieved {email_count} emails")
                
                # Test email status update
                success, _ = self.run_test(
                    "Update Email Status", "PUT", 
                    f"/emails/{email_id}/status", params={'status': 'Sent'}
                )
                if success:
                    self.log(f"   Email marked as sent")
                    return True
        
        return False

    def test_email_editing(self):
        """Test email content editing"""
        if not self.email_ids:
            self.log("⚠️  Skipping email editing - no emails available")
            return True
            
        self.log("\n✏️  Testing Email Editing...")
        
        email_id = self.email_ids[0]
        
        # Update email content
        update_data = {
            "subject": "Updated: Remote Engineering Opportunity at Oak Tree",
            "body": "Hi there,\n\nUpdated email content for testing.\n\nBest,\nAshish"
        }
        
        success, _ = self.run_test(
            "Update Email Content", "PUT", 
            f"/emails/{email_id}", data=update_data
        )
        
        return success

    def test_export_functionality(self):
        """Test CSV export endpoints"""
        self.log("\n📤 Testing Export Functionality...")
        
        # Test leads export
        success, response = self.run_test(
            "Export Leads CSV", "GET", "/export/leads", 
            expected_status=200
        )
        
        if success:
            self.log("   Leads export successful")
            
            # Test companies export  
            success, response = self.run_test(
                "Export Companies CSV", "GET", "/export/companies", 
                expected_status=200
            )
            
            if success:
                self.log("   Companies export successful")
                return True
        
        return False

    def test_pipeline_automation(self):
        """Test full pipeline automation"""
        self.log("\n🚀 Testing Full Pipeline Automation...")
        
        pipeline_params = {
            'countries': ['USA', 'UK'],
            'job_count': 15
        }
        
        success, response = self.run_test(
            "Run Full Pipeline", "POST", "/pipeline/run", 
            params=pipeline_params
        )
        
        if success and response.get('pipeline_complete'):
            summary = response.get('summary', '')
            self.log(f"   Pipeline completed: {summary}")
            
            # Verify data was created
            time.sleep(2)  # Allow for data processing
            
            success, stats = self.run_test("Verify Pipeline Results", "GET", "/dashboard/stats")
            if success and stats.get('total_leads', 0) > 0:
                self.log(f"   Pipeline generated {stats.get('total_leads', 0)} leads")
                return True
        
        return False

    def run_all_tests(self):
        """Run comprehensive backend API tests"""
        self.log("🚀 Starting AI Growth Agent API Testing...")
        self.log(f"Testing endpoint: {self.base_url}")
        
        # Core API Tests
        tests = [
            ("Root Endpoint", self.test_root_endpoint),
            ("Dashboard Stats", self.test_dashboard_stats),
            ("Job Search Workflow", self.test_job_search_workflow),
            ("Company Qualification", self.test_company_qualification), 
            ("Decision Makers", self.test_decision_makers),
            ("Lead Generation", self.test_leads_generation),
            ("Lead Updates", self.test_lead_updates),
            ("AI Email Generation", self.test_email_generation),
            ("Email Editing", self.test_email_editing),
            ("Export Functionality", self.test_export_functionality),
            ("Full Pipeline", self.test_pipeline_automation),
        ]
        
        failed_tests = []
        
        for test_name, test_func in tests:
            try:
                if not test_func():
                    failed_tests.append(test_name)
            except Exception as e:
                self.log(f"❌ {test_name} failed with exception: {str(e)}")
                failed_tests.append(test_name)
        
        # Final Results
        self.log(f"\n📊 Test Results:")
        self.log(f"   Tests Run: {self.tests_run}")
        self.log(f"   Tests Passed: {self.tests_passed}")
        self.log(f"   Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if failed_tests:
            self.log(f"\n❌ Failed Test Suites: {', '.join(failed_tests)}")
            return False
        else:
            self.log(f"\n✅ All test suites completed successfully!")
            return True

def main():
    tester = AIGrowthAgentTester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())