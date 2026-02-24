#!/usr/bin/env python3
import requests
import sys
import time
from datetime import datetime

class OakTreeAPITester:
    def __init__(self, base_url="https://oak-outreach-engine.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def run_test(self, name, method, endpoint, expected_status=200, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   {method} {endpoint}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ PASSED - Status: {response.status_code}")
                
                # Log response size for debugging
                try:
                    resp_json = response.json()
                    if isinstance(resp_json, dict):
                        if 'platforms' in resp_json:
                            print(f"   📊 Found {len(resp_json['platforms'])} platforms")
                        elif 'jobs' in resp_json:
                            print(f"   📊 Found {len(resp_json['jobs'])} jobs")
                        elif 'companies' in resp_json:
                            print(f"   📊 Found {len(resp_json['companies'])} companies")
                        elif 'total_records' in resp_json:
                            print(f"   📊 Total records: {resp_json['total_records']}")
                except:
                    pass
                    
            else:
                print(f"❌ FAILED - Expected {expected_status}, got {response.status_code}")
                try:
                    error_detail = response.json()
                    print(f"   Error: {error_detail}")
                except:
                    print(f"   Error: {response.text[:200]}")

            result = {
                "test": name,
                "method": method,
                "endpoint": endpoint,
                "expected": expected_status,
                "actual": response.status_code,
                "passed": success
            }
            
            self.test_results.append(result)
            
            return success, response.json() if success else {}

        except requests.exceptions.Timeout:
            print(f"❌ FAILED - Request timeout (30s)")
            self.test_results.append({
                "test": name,
                "method": method,
                "endpoint": endpoint,
                "expected": expected_status,
                "actual": "TIMEOUT",
                "passed": False
            })
            return False, {}
        except Exception as e:
            print(f"❌ FAILED - Error: {str(e)}")
            self.test_results.append({
                "test": name,
                "method": method, 
                "endpoint": endpoint,
                "expected": expected_status,
                "actual": f"ERROR: {str(e)}",
                "passed": False
            })
            return False, {}

def main():
    print("🌳 Starting Oak Tree AI Growth Agent Backend Tests")
    print(f"⏰ Started at: {datetime.now()}")
    print("=" * 60)
    
    tester = OakTreeAPITester()
    
    # Core API Tests
    print("\n📡 CORE API TESTS")
    tester.run_test("API Root", "GET", "")
    tester.run_test("Dashboard Stats", "GET", "dashboard/stats")
    
    # Job Platform Tests - Testing TheirStack inclusion
    print("\n🔍 JOB PLATFORM TESTS (TheirStack Verification)")
    success, platforms_data = tester.run_test("Get Job Platforms", "GET", "jobs/platforms")
    
    if success and platforms_data:
        platforms = platforms_data.get('platforms', [])
        platform_names = [p.get('name', '') for p in platforms]
        theirstack_found = any('TheirStack' in name for name in platform_names)
        
        print(f"   🔍 Found platforms: {', '.join(platform_names)}")
        print(f"   🎯 TheirStack included: {'✅ YES' if theirstack_found else '❌ NO'}")
        
        if len(platforms) == 8:
            print(f"   ✅ Correct platform count: 8")
        else:
            print(f"   ❌ Expected 8 platforms, found {len(platforms)}")
    
    # Old Data Manager API Tests
    print("\n📊 OLD DATA MANAGER TESTS")
    tester.run_test("Old Data Status", "GET", "old-data/status")
    tester.run_test("Old Data Companies", "GET", "old-data/companies?status=all&page=1&limit=10") 
    
    # Check if endpoints exist (will return method not allowed or proper response)
    tester.run_test("Old Data Upload Endpoint", "POST", "old-data/upload", expected_status=422)  # 422 = validation error (no file)
    tester.run_test("Old Data Process Batch", "POST", "old-data/process-batch", expected_status=200)
    tester.run_test("Old Data Batch Size Update", "PUT", "old-data/batch-size?new_size=1000", expected_status=200)
    
    # Job Search Tests
    print("\n🔍 JOB SEARCH TESTS")
    tester.run_test("Get Jobs", "GET", "jobs")
    tester.run_test("Search Jobs", "POST", "jobs/search", data={
        "countries": ["USA"],
        "use_google_search": False,  # Use mock data for faster testing
        "count": 5
    })
    
    # Company Tests
    print("\n🏢 COMPANY TESTS") 
    tester.run_test("Get Companies", "GET", "companies")
    tester.run_test("Qualify Companies", "POST", "companies/qualify")
    
    # Decision Maker Tests
    print("\n👥 DECISION MAKER TESTS")
    tester.run_test("Get Decision Makers", "GET", "decision-makers")
    tester.run_test("Identify Decision Makers", "POST", "decision-makers/identify")
    
    # Lead Tests
    print("\n🎯 LEAD TESTS")
    tester.run_test("Get Leads", "GET", "leads")
    tester.run_test("Generate Leads", "POST", "leads/generate")
    
    # Email Tests
    print("\n📧 EMAIL TESTS")
    tester.run_test("Get Emails", "GET", "emails")
    
    # Pipeline Test
    print("\n🚀 PIPELINE TESTS")
    tester.run_test("Run Pipeline", "POST", "pipeline/run", data={
        "countries": ["USA"],
        "job_count": 5
    })
    
    # Settings Tests
    print("\n⚙️  SETTINGS TESTS")
    tester.run_test("Get Settings", "GET", "settings")
    
    # Export Tests
    print("\n📤 EXPORT TESTS")
    tester.run_test("Export Leads CSV", "GET", "export/leads")
    tester.run_test("Export Companies CSV", "GET", "export/companies")
    
    # Print Results Summary
    print("\n" + "=" * 60)
    print("🏆 TEST RESULTS SUMMARY")
    print("=" * 60)
    print(f"📊 Tests Run: {tester.tests_run}")
    print(f"✅ Tests Passed: {tester.tests_passed}")
    print(f"❌ Tests Failed: {tester.tests_run - tester.tests_passed}")
    print(f"📈 Success Rate: {(tester.tests_passed / tester.tests_run * 100):.1f}%")
    
    # Show failed tests
    failed_tests = [t for t in tester.test_results if not t['passed']]
    if failed_tests:
        print(f"\n❌ FAILED TESTS ({len(failed_tests)}):")
        for test in failed_tests:
            print(f"   • {test['test']}: Expected {test['expected']}, got {test['actual']}")
    
    # Key Features Check
    print(f"\n🔍 KEY FEATURES VERIFICATION:")
    
    # Check TheirStack platform
    theirstack_test = next((t for t in tester.test_results if t['test'] == 'Get Job Platforms'), None)
    if theirstack_test and theirstack_test['passed']:
        print("✅ Job platforms API working")
    else:
        print("❌ Job platforms API failed")
    
    # Check Old Data APIs
    old_data_tests = [t for t in tester.test_results if 'Old Data' in t['test']]
    old_data_passed = sum(1 for t in old_data_tests if t['passed'])
    print(f"{'✅' if old_data_passed >= 3 else '❌'} Old Data Manager APIs: {old_data_passed}/{len(old_data_tests)} working")
    
    # Check Core Pipeline
    pipeline_tests = [t for t in tester.test_results if t['test'] in ['Run Pipeline', 'Get Jobs', 'Get Companies', 'Get Leads']]
    pipeline_passed = sum(1 for t in pipeline_tests if t['passed'])
    print(f"{'✅' if pipeline_passed >= 3 else '❌'} Core Pipeline: {pipeline_passed}/{len(pipeline_tests)} working")
    
    print(f"\n⏰ Completed at: {datetime.now()}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())