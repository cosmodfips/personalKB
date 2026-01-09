import asyncio
import httpx
import sys
import os

# Ensure app module can be imported
sys.path.append(os.getcwd())

API_URL = "http://localhost:8000/api/v1/tasks/"

async def test_duplicate_submission():
    try:
        print("🚀 Testing Duplicate Plugin Submission", flush=True)
        print("-" * 50, flush=True)

        import time
        url = f"https://example.com/duplicate-test-{int(time.time())}"
        print(f"Testing with URL: {url}", flush=True)
        
        # 1. First Submission
        payload1 = {
            "url": url,
            "title": "Duplicate Test - Attempt 1",
            "content": "This is the first content submission.",
            "source": "plugin"
        }
        
        print("\n1️⃣  Sending First Submission...", flush=True)
        async with httpx.AsyncClient() as client:
            resp1 = await client.post(API_URL, json=payload1)
            if resp1.status_code == 201:
                data1 = resp1.json()
                print(f"✅ First Success: Task {data1['id']}, Doc {data1['document_id']}", flush=True)
                doc_id_1 = data1['document_id']
            else:
                print(f"❌ First Failed: {resp1.status_code}", flush=True)
                print(resp1.text, flush=True)
                return

        # 2. Second Submission (Same URL, New Content)
        payload2 = {
            "url": url,
            "title": "Duplicate Test - Attempt 2",
            "content": "This is the SECOND content submission with different text.",
            "source": "plugin"
        }
        
        print("\n2️⃣  Sending Second Submission (Same URL)...", flush=True)
        async with httpx.AsyncClient() as client:
            resp2 = await client.post(API_URL, json=payload2)
            if resp2.status_code == 201:
                data2 = resp2.json()
                print(f"✅ Second Success: Task {data2['id']}, Doc {data2['document_id']}", flush=True)
                doc_id_2 = data2['document_id']
                
                # Verification
                if data1['id'] == data2['id']:
                    print("✅ Task ID preserved (Correct)", flush=True)
                else:
                    print(f"⚠️ Task ID changed: {data1['id']} -> {data2['id']} (Unexpected)", flush=True)
                    
                if doc_id_1 != doc_id_2:
                    print("✅ Document ID changed (Correct: New document created)", flush=True)
                else:
                    print("❌ Document ID same (Error: Content not updated/appended)", flush=True)
            else:
                print(f"❌ Second Failed: {resp2.status_code}", flush=True)
                print(resp2.text, flush=True)
    except Exception as e:
        print(f"❌ Unexpected Error: {e}", flush=True)

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(test_duplicate_submission())
