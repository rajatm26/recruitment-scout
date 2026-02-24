#!/usr/bin/env python3

import requests
import json
import sys
import time
from datetime import datetime

def test_ai_email_generation():
    """Test AI email generation functionality specifically"""
    base_url = "https://oak-outreach-engine.preview.emergentagent.com/api"
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 🧪 Testing AI Email Generation...")
    
    session = requests.Session()
    session.headers.update({'Content-Type': 'application/json'})
    
    try:
        # 1. First get available leads
        print("📋 Getting available leads...")
        response = session.get(f"{base_url}/leads")
        
        if response.status_code != 200:
            print(f"❌ Failed to get leads: {response.status_code}")
            return False
            
        leads = response.json().get('leads', [])
        print(f"✅ Found {len(leads)} leads")
        
        if not leads:
            print("⚠️ No leads available for email generation")
            return False
            
        # 2. Try to generate email for first lead
        lead = leads[0]
        print(f"🎯 Generating email for: {lead['decision_maker_name']} at {lead['company_name']}")
        
        email_data = {
            "lead_id": lead['id'],
            "custom_prompt": "Focus on remote work benefits and quick hiring. Keep it professional but personable."
        }
        
        print("🤖 Calling AI email generation...")
        response = session.post(f"{base_url}/emails/generate", json=email_data)
        
        if response.status_code == 200:
            email_result = response.json()
            print("✅ AI Email Generated Successfully!")
            print(f"   Subject: {email_result.get('subject', 'N/A')}")
            print(f"   To: {email_result.get('to_name', 'N/A')} ({email_result.get('to_email', 'N/A')})")
            print(f"   Body Length: {len(email_result.get('body', ''))} characters")
            print(f"   Status: {email_result.get('status', 'N/A')}")
            
            # Show preview of email body
            body = email_result.get('body', '')
            if body:
                print("\n📧 Email Preview:")
                print("-" * 50)
                print(body[:300] + "..." if len(body) > 300 else body)
                print("-" * 50)
            
            return True
        else:
            print(f"❌ AI Email Generation Failed: {response.status_code}")
            print(f"   Response: {response.text[:300]}...")
            return False
            
    except Exception as e:
        print(f"❌ Exception during AI email testing: {str(e)}")
        return False

def main():
    success = test_ai_email_generation()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())