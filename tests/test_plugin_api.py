import asyncio
import httpx
from app.models.domain import TaskSource, TaskStatus

API_URL = "http://localhost:8000/api/v1/tasks/"

async def test_plugin_submission():
    print("🚀 Testing Plugin API Submission")
    print("-" * 50)

    # 模拟插件发送的数据
    payload = {
        "url": "https://example.com/test-plugin-submission",
        "title": "Test Plugin Submission",
        "content": "This is a test content submitted directly via the API, simulating a browser extension.",
        "source": "plugin"
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(API_URL, json=payload)
            
            if response.status_code == 201:
                data = response.json()
                print("✅ API Request Successful")
                print(f"   Task ID: {data['id']}")
                print(f"   Status:  {data['status']}")
                print(f"   Source:  {data['source']}")
                print(f"   Doc ID:  {data['document_id']}")
                
                if data['status'] == TaskStatus.COMPLETED and data['document_id']:
                    print("✅ Logic Verified: Task automatically completed and Document created.")
                else:
                    print("❌ Logic Error: Task should be COMPLETED immediately.")
            else:
                print(f"❌ API Request Failed: {response.status_code}")
                print(response.text)
                
        except httpx.RequestError as e:
            print(f"❌ Connection Error: {e}")
            print("   Make sure the backend server is running: 'uvicorn app.main:app --reload'")

if __name__ == "__main__":
    asyncio.run(test_plugin_submission())
