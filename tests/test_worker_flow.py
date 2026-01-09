import asyncio
import httpx
import time
from app.models.domain import TaskStatus

API_URL = "http://localhost:8000/api/v1/tasks/"

async def test_worker_flow():
    print("🚀 Testing Worker Flow (End-to-End)")
    print("-" * 50)

    # 1. 提交一个真实的可抓取 URL
    target_url = "https://example.com"
    payload = {
        "url": target_url,
        "source": "crawler"
    }

    async with httpx.AsyncClient() as client:
        try:
            # Step 1: Create Task
            response = await client.post(API_URL, json=payload)
            if response.status_code == 201 or response.status_code == 200:
                data = response.json()
                task_id = data['id']
                print(f"✅ Task Created: ID={task_id}, Status={data['status']}")
            else:
                print(f"❌ Failed to create task: {response.text}")
                return

            # Step 2: Poll for completion
            print("⏳ Waiting for worker to process...")
            max_retries = 10
            for i in range(max_retries):
                await asyncio.sleep(2)
                
                resp = await client.get(f"{API_URL}{task_id}")
                task_data = resp.json()
                status = task_data['status']
                
                print(f"   [{i+1}/{max_retries}] Current Status: {status}")
                
                if status == TaskStatus.COMPLETED:
                    print(f"✅ Worker Successfully Processed Task!")
                    print(f"   Document ID: {task_data.get('document_id')}")
                    return
                elif status == TaskStatus.FAILED:
                    print(f"❌ Worker Failed to Process Task.")
                    print(f"   Error: {task_data.get('error_msg')}")
                    return
            
            print("❌ Timeout waiting for worker.")

        except httpx.RequestError as e:
            print(f"❌ Connection Error: {e}")
            print("   Make sure the backend server is running.")

if __name__ == "__main__":
    asyncio.run(test_worker_flow())
