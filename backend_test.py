import requests
import sys
import json
import time
from datetime import datetime

class AIGrowthAgentTester:
    def __init__(self, base_url="https://oak-outreach-engine.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    self.test_results.append({
                        "test": name,
                        "status": "PASSED",
                        "response_code": response.status_code,
                        "response_data": response_data
                    })
                    return success, response_data
                except:
                    self.test_results.append({
                        "test": name,
                        "status": "PASSED",
                        "response_code": response.status_code,
                        "response_data": "Non-JSON response"
                    })
                    return success, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"Response: {response.text[:200]}...")
                self.test_results.append({
                    "test": name,
                    "status": "FAILED",
                    "response_code": response.status_code,
                    "response_data": response.text[:200]
                })
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.test_results.append({
                "test": name,
                "status": "ERROR",
                "error": str(e)
            })
            return False, {}

    def test_job_platforms_endpoint(self):
        """Test available job platforms endpoint"""
        success, response = self.run_test(
            "Get Available Job Platforms",
            "GET",
            "jobs/platforms",
            200
        )
        
        if success:
            platforms = response.get('platforms', [])
            print(f"   Found {len(platforms)} platforms:")
            expected_platforms = ['linkedin', 'indeed', 'wellfound', 'remoteok', 'remoterocketship', 'eurotechjobs', 'talenthubstaff']
            
            for platform in platforms:
                name = platform.get('name', 'Unknown')
                key = platform.get('key', 'unknown')
                print(f"     - {name} (key: {key})")
                
            # Check if all 7 expected platforms are present
            platform_keys = [p.get('key') for p in platforms]
            missing_platforms = [p for p in expected_platforms if p not in platform_keys]
            if missing_platforms:
                print(f"   ⚠️ Missing platforms: {missing_platforms}")
            else:
                print(f"   ✅ All 7 expected platforms present")
        
        return success, response

    def test_job_search_google(self):
        """Test job search via Google Search"""
        success, response = self.run_test(
            "Job Search via Google (Small batch)",
            "POST",
            "jobs/search",
            200,
            data={
                "countries": ["USA"],
                "platforms": ["linkedin", "indeed"],
                "job_titles": ["Software Engineer"],
                "use_google_search": True,
                "count": 5
            }
        )
        
        if success:
            jobs = response.get('jobs', [])
            total = response.get('total', 0)
            source = response.get('source', 'unknown')
            platforms_searched = response.get('platforms_searched', [])
            
            print(f"   Jobs found: {total}")
            print(f"   Data source: {source}")
            print(f"   Platforms searched: {platforms_searched}")
            
            if jobs:
                job = jobs[0]
                print(f"   Sample job: {job.get('job_title', 'N/A')} at {job.get('company_name', 'N/A')}")
                print(f"   Platform: {job.get('source_platform', 'N/A')}")
        
        return success, response

    def test_job_search_specific_platform(self):
        """Test searching specific platform"""
        success, response = self.run_test(
            "Search Specific Platform (LinkedIn)",
            "POST",
            "jobs/search-platform",
            200,
            data={
                "platform": "linkedin",
                "job_title": "Software Engineer", 
                "country": "USA",
                "max_results": 3
            }
        )
        
        if success:
            jobs = response.get('jobs', [])
            platform = response.get('platform', 'Unknown')
            print(f"   Platform: {platform}")
            print(f"   Jobs found: {len(jobs)}")
        
        return success, response

    def test_settings_endpoint(self):
        """Test settings GET endpoint for new integrations"""
        success, response = self.run_test(
            "Get Settings Status",
            "GET",
            "settings",
            200
        )
        
        if success:
            print(f"   OpenAI configured: {response.get('openai', {}).get('configured', False)}")
            print(f"   OpenAI model: {response.get('openai', {}).get('model', 'N/A')}")
            print(f"   Apollo configured: {response.get('apollo', {}).get('configured', False)}")
            print(f"   Email configured: {response.get('email', {}).get('configured', False)}")
            print(f"   Job scraping configured: {response.get('job_scraping', {}).get('configured', False)}")
            print(f"   Job scraping method: {response.get('job_scraping', {}).get('method', 'N/A')}")
            
            # Check job scraping platforms
            platforms = response.get('job_scraping', {}).get('platforms', [])
            if platforms:
                print(f"   Job platforms: {', '.join(platforms)}")
        
        return success, response

    def test_apollo_api_key_update(self):
        """Test Apollo API key saving"""
        test_key = "test_apollo_key_123456"
        success, response = self.run_test(
            "Save Apollo API Key",
            "POST", 
            "settings",
            200,
            data={"apollo_api_key": test_key}
        )
        return success, response

    def test_smtp_credentials_update(self):
        """Test SMTP credentials saving (placeholder mode)"""
        success, response = self.run_test(
            "Save SMTP Credentials",
            "POST",
            "settings", 
            200,
            data={
                "smtp_email": "test@gmail.com",
                "smtp_password": "test_app_password"
            }
        )
        return success, response

    def test_email_send_endpoint(self):
        """Test email send endpoint (placeholder mode)"""
        # First generate a lead and email
        pipeline_success, _ = self.run_test(
            "Run Pipeline for Email Test",
            "POST",
            "pipeline/run",
            200,
            data={"job_count": 5}
        )
        
        if not pipeline_success:
            print("   ⚠️ Pipeline failed, cannot test email send")
            return False, {}
            
        # Get leads
        leads_success, leads_response = self.run_test(
            "Get Leads for Email Send Test",
            "GET",
            "leads",
            200
        )
        
        if not leads_success or not leads_response.get('leads'):
            print("   ⚠️ No leads available, cannot test email send")
            return False, {}
            
        lead = leads_response['leads'][0]
        
        # Generate email
        email_success, email_response = self.run_test(
            "Generate Email for Send Test",
            "POST", 
            "emails/generate",
            200,
            data={"lead_id": lead['id']}
        )
        
        if not email_success:
            print("   ⚠️ Email generation failed")
            return False, {}
            
        email_id = email_response.get('id')
        
        # Test email send (placeholder)
        success, response = self.run_test(
            "Send Email (Placeholder Mode)",
            "POST",
            f"emails/{email_id}/send",
            200
        )
        
        if success:
            placeholder = response.get('placeholder', False)
            sent = response.get('sent', False)
            message = response.get('message', '')
            print(f"   Email send status: {message}")
            print(f"   Placeholder mode: {placeholder}")
            print(f"   Actually sent: {sent}")
            
        return success, response

    def test_linkedin_credentials_update(self):
        """Test LinkedIn OAuth credentials saving"""
        success, response = self.run_test(
            "Save LinkedIn Credentials",
            "POST",
            "settings",
            200,
            data={
                "linkedin_client_id": "test_linkedin_client_id", 
                "linkedin_client_secret": "test_linkedin_client_secret"
            }
        )
        return success, response

    def test_gmail_oauth_login(self):
        """Test Gmail OAuth login initiation"""
        success, response = self.run_test(
            "Gmail OAuth Login",
            "GET",
            "oauth/gmail/login",
            200
        )
        
        if success and 'auth_url' in response:
            print(f"   Auth URL generated: {response['auth_url'][:50]}...")
        
        return success, response

    def test_linkedin_oauth_login(self):
        """Test LinkedIn OAuth login initiation"""
        success, response = self.run_test(
            "LinkedIn OAuth Login", 
            "GET",
            "oauth/linkedin/login",
            200
        )
        
        if success and 'auth_url' in response:
            print(f"   Auth URL generated: {response['auth_url'][:50]}...")
        
        return success, response

    def test_dashboard_stats(self):
        """Test dashboard stats to ensure core functionality still works"""
        success, response = self.run_test(
            "Dashboard Stats (Core Feature Check)",
            "GET", 
            "dashboard/stats",
            200
        )
        
        if success:
            print(f"   Total leads: {response.get('total_leads', 0)}")
            print(f"   Total companies: {response.get('total_companies', 0)}")
        
        return success, response

    def test_pipeline_run(self):
        """Test pipeline run to ensure main functionality works"""
        success, response = self.run_test(
            "Pipeline Run (Core Feature Check)",
            "POST",
            "pipeline/run", 
            200,
            data={}
        )
        
        if success:
            print(f"   Jobs found: {response.get('jobs_found', 0)}")
            print(f"   Leads generated: {response.get('leads_generated', 0)}")
        
        return success, response

    def test_email_generation_basics(self):
        """Test basic email functionality"""
        # First get some leads
        success, leads_response = self.run_test(
            "Get Leads for Email Test",
            "GET",
            "leads",
            200
        )
        
        if success and leads_response.get('leads'):
            lead = leads_response['leads'][0]
            success, email_response = self.run_test(
                "Generate Email (Core AI Feature)",
                "POST",
                "emails/generate",
                200,
                data={
                    "lead_id": lead['id'],
                    "custom_prompt": "Test email generation"
                }
            )
            
            if success:
                print(f"   Email generated for: {email_response.get('to_name', 'Unknown')}")
                print(f"   Subject: {email_response.get('subject', 'No subject')[:50]}...")
            
            return success, email_response
        
        return False, {}

def main():
    print("🚀 Starting AI Growth Agent Integration Tests\n")
    
    tester = AIGrowthAgentTester()
    
    # Test job search functionality first
    print("=" * 50)
    print("TESTING JOB SEARCH FUNCTIONALITY")
    print("=" * 50)
    
    tester.test_job_platforms_endpoint()
    time.sleep(1)
    tester.test_job_search_google()
    time.sleep(2) # Rate limiting for Google
    tester.test_job_search_specific_platform()
    
    # Test settings functionality
    print("\n" + "=" * 50)
    print("TESTING SETTINGS INTEGRATION")
    print("=" * 50)
    
    tester.test_settings_endpoint()
    tester.test_apollo_api_key_update()
    tester.test_smtp_credentials_update()
    
    # Test core pipeline functionality
    print("\n" + "=" * 50)
    print("TESTING CORE PIPELINE")
    print("=" * 50)
    
    tester.test_dashboard_stats()
    tester.test_pipeline_run()
    
    # Test email functionality
    print("\n" + "=" * 50)
    print("TESTING EMAIL FEATURES")
    print("=" * 50)
    
    tester.test_email_generation_basics()
    tester.test_email_send_endpoint()
    
    # Print final results
    print("\n" + "=" * 60)
    print("FINAL TEST RESULTS")
    print("=" * 60)
    print(f"📊 Tests passed: {tester.tests_passed}/{tester.tests_run}")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
    else:
        print("⚠️  Some tests failed - check details above")
    
    # Save detailed results
    with open('/app/backend_test_results.json', 'w') as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "tests_passed": tester.tests_passed,
            "tests_run": tester.tests_run, 
            "success_rate": round((tester.tests_passed / tester.tests_run) * 100, 1) if tester.tests_run > 0 else 0,
            "detailed_results": tester.test_results
        }, f, indent=2)
    
    return 0 if tester.tests_passed >= (tester.tests_run * 0.7) else 1

if __name__ == "__main__":
    sys.exit(main())