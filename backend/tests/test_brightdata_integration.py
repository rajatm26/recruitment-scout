"""
Tests for Bright Data SERP API Integration
- Settings API returns brightdata configuration status
- Bright Data API key can be saved/updated
- Job Search returns source indicator (brightdata or google_search)
- All 8 job platforms are available
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestSettingsAPI:
    """Settings endpoint tests for Bright Data configuration"""
    
    def test_get_settings_returns_brightdata_config(self):
        """GET /api/settings should return brightdata configuration status"""
        response = requests.get(f"{BASE_URL}/api/settings")
        assert response.status_code == 200
        
        data = response.json()
        
        # Validate brightdata section exists
        assert "brightdata" in data
        assert "configured" in data["brightdata"]
        assert "api_key_set" in data["brightdata"]
        assert "sdk_available" in data["brightdata"]
        
        # Validate job_scraping section shows method
        assert "job_scraping" in data
        assert "method" in data["job_scraping"]
        assert data["job_scraping"]["method"] in ["Google Search", "Bright Data SERP"]
        
        print(f"Bright Data configured: {data['brightdata']['configured']}")
        print(f"Job scraping method: {data['job_scraping']['method']}")
    
    def test_settings_returns_all_8_platforms(self):
        """GET /api/settings should list all 8 job platforms"""
        response = requests.get(f"{BASE_URL}/api/settings")
        assert response.status_code == 200
        
        data = response.json()
        platforms = data.get("job_scraping", {}).get("platforms", [])
        
        expected_platforms = [
            "linkedin", "indeed", "wellfound", "remoteok",
            "remoterocketship", "eurotechjobs", "talenthubstaff", "theirstack"
        ]
        
        assert len(platforms) == 8, f"Expected 8 platforms, got {len(platforms)}"
        for platform in expected_platforms:
            assert platform in platforms, f"Platform '{platform}' missing"
        
        print(f"All 8 platforms present: {platforms}")
    
    def test_save_brightdata_api_key(self):
        """POST /api/settings should save Bright Data API key"""
        # Save a test API key
        response = requests.post(
            f"{BASE_URL}/api/settings",
            json={"brightdata_api_key": "test_api_key_for_testing"}
        )
        assert response.status_code == 200
        assert response.json().get("message") == "Settings updated successfully"
        
        # Verify it's configured
        settings_response = requests.get(f"{BASE_URL}/api/settings")
        assert settings_response.status_code == 200
        
        data = settings_response.json()
        assert data["brightdata"]["configured"] == True
        assert data["brightdata"]["api_key_set"] == True
        assert data["job_scraping"]["method"] == "Bright Data SERP"
        
        print("Bright Data API key saved successfully")
        
        # Reset API key for clean state
        requests.post(f"{BASE_URL}/api/settings", json={"brightdata_api_key": ""})
    
    def test_brightdata_not_configured_without_key(self):
        """When no API key is set, brightdata should show as not configured"""
        # First reset API key
        requests.post(f"{BASE_URL}/api/settings", json={"brightdata_api_key": ""})
        
        response = requests.get(f"{BASE_URL}/api/settings")
        assert response.status_code == 200
        
        data = response.json()
        assert data["brightdata"]["configured"] == False
        assert data["job_scraping"]["method"] == "Google Search"
        
        print("Bright Data correctly shows as not configured without API key")


class TestJobPlatformsAPI:
    """Job platforms endpoint tests"""
    
    def test_get_platforms_returns_all_8(self):
        """GET /api/jobs/platforms should return all 8 job platforms"""
        response = requests.get(f"{BASE_URL}/api/jobs/platforms")
        assert response.status_code == 200
        
        data = response.json()
        assert "platforms" in data
        
        platforms = data["platforms"]
        assert len(platforms) == 8, f"Expected 8 platforms, got {len(platforms)}"
        
        expected = {
            "linkedin": "LinkedIn Jobs",
            "indeed": "Indeed",
            "wellfound": "Wellfound",
            "remoteok": "RemoteOK",
            "remoterocketship": "remoterocketship",
            "eurotechjobs": "EuroTechJobs",
            "talenthubstaff": "TalentHubStaff",
            "theirstack": "TheirStack"
        }
        
        for platform in platforms:
            assert "key" in platform
            assert "name" in platform
            assert "site" in platform
            assert platform["key"] in expected
            assert platform["name"] == expected[platform["key"]]
        
        print(f"All 8 platforms verified: {[p['name'] for p in platforms]}")


class TestJobSearchSourceIndicator:
    """Job search source indicator tests"""
    
    def test_job_search_returns_source_google_search(self):
        """POST /api/jobs/search should return source=google_search when Bright Data not configured"""
        # First ensure Bright Data is not configured
        requests.post(f"{BASE_URL}/api/settings", json={"brightdata_api_key": ""})
        
        # Small search to avoid timeout
        params = {
            "countries": ["USA"],
            "count": "5",
            "use_google_search": "true"
        }
        
        response = requests.post(f"{BASE_URL}/api/jobs/search", params=params, timeout=60)
        assert response.status_code == 200
        
        data = response.json()
        
        # Should have source field
        assert "source" in data
        # Without Bright Data, should fallback to google_search or include mock
        source = data["source"]
        assert source in ["google_search", "google_search+mock", "mock_data"]
        
        # Should indicate brightdata is not enabled
        assert "brightdata_enabled" in data
        assert data["brightdata_enabled"] == False
        
        print(f"Job search source: {source}")
        print(f"Bright Data enabled: {data['brightdata_enabled']}")
    
    def test_job_search_response_structure(self):
        """POST /api/jobs/search should return proper response structure"""
        params = {
            "countries": ["USA"],
            "count": "5"
        }
        
        response = requests.post(f"{BASE_URL}/api/jobs/search", params=params, timeout=60)
        assert response.status_code == 200
        
        data = response.json()
        
        # Validate response structure
        assert "jobs" in data
        assert "total" in data
        assert "source" in data
        assert "brightdata_enabled" in data
        assert "platforms_searched" in data
        
        assert isinstance(data["jobs"], list)
        assert isinstance(data["total"], int)
        assert isinstance(data["platforms_searched"], list)
        
        print(f"Job search returned {data['total']} jobs")
        print(f"Platforms searched: {data['platforms_searched']}")


class TestBrightDataConfigToggle:
    """Test the toggle between Bright Data and Google Search"""
    
    def test_config_toggle_updates_method(self):
        """When Bright Data key is set/unset, method should toggle accordingly"""
        # Step 1: Ensure not configured
        requests.post(f"{BASE_URL}/api/settings", json={"brightdata_api_key": ""})
        
        response = requests.get(f"{BASE_URL}/api/settings")
        data = response.json()
        assert data["job_scraping"]["method"] == "Google Search"
        print("Step 1: Without API key, method is 'Google Search'")
        
        # Step 2: Set API key
        requests.post(f"{BASE_URL}/api/settings", json={"brightdata_api_key": "test_key_123"})
        
        response = requests.get(f"{BASE_URL}/api/settings")
        data = response.json()
        assert data["job_scraping"]["method"] == "Bright Data SERP"
        print("Step 2: With API key, method is 'Bright Data SERP'")
        
        # Step 3: Remove API key
        requests.post(f"{BASE_URL}/api/settings", json={"brightdata_api_key": ""})
        
        response = requests.get(f"{BASE_URL}/api/settings")
        data = response.json()
        assert data["job_scraping"]["method"] == "Google Search"
        print("Step 3: After removing API key, method is 'Google Search' again")


# Cleanup fixture
@pytest.fixture(scope="module", autouse=True)
def cleanup():
    """Cleanup after all tests - reset Bright Data API key"""
    yield
    # Reset API key after tests
    requests.post(f"{BASE_URL}/api/settings", json={"brightdata_api_key": ""})
    print("\nCleanup: Reset Bright Data API key")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
