import asyncio
import httpx
import sys
import os
import time

# Ensure app module can be imported
sys.path.append(os.getcwd())

from app.services.vector_store import vector_store

API_URL = "http://localhost:8000/api/v1/tasks/"

async def verify_plugin_flow():
    print("🚀 Verifying Plugin Flow (API + Vector DB)", flush=True)
    print("-" * 50, flush=True)

    # Use a unique URL to avoid collisions with previous tests
    timestamp = int(time.time())
    url = f"https://example.com/plugin-verify-{timestamp}"
    print(f"Target URL: {url}", flush=True)

    # --- Step 1: First Submission ---
    content1 = "This is the first version of the content. It has some unique keywords like APPLE."
    payload1 = {
        "url": url,
        "title": f"Plugin Verify {timestamp} - V1",
        "content": content1,
        "source": "plugin"
    }

    print("\n1️⃣  Sending First Submission...", flush=True)
    doc_id_1 = None
    async with httpx.AsyncClient() as client:
        resp = await client.post(API_URL, json=payload1)
        if resp.status_code == 201:
            data = resp.json()
            doc_id_1 = data['document_id']
            print(f"✅ Success: Task {data['id']}, Doc {doc_id_1}", flush=True)
        else:
            print(f"❌ Failed: {resp.status_code} - {resp.text}", flush=True)
            return

    # --- Step 2: Second Submission (Duplicate URL) ---
    content2 = "This is the SECOND version. It talks about BANANA instead of apple."
    payload2 = {
        "url": url,
        "title": f"Plugin Verify {timestamp} - V2",
        "content": content2,
        "source": "plugin"
    }

    print("\n2️⃣  Sending Second Submission (Same URL)...", flush=True)
    doc_id_2 = None
    async with httpx.AsyncClient() as client:
        resp = await client.post(API_URL, json=payload2)
        if resp.status_code == 201:
            data = resp.json()
            doc_id_2 = data['document_id']
            print(f"✅ Success: Task {data['id']}, Doc {doc_id_2}", flush=True)
        else:
            print(f"❌ Failed: {resp.status_code} - {resp.text}", flush=True)
            return

    # --- Step 3: API Logic Verification ---
    if doc_id_1 and doc_id_2 and doc_id_1 != doc_id_2:
        print(f"✅ Logic Verified: New Document created ({doc_id_1} -> {doc_id_2})", flush=True)
    else:
        print(f"❌ Logic Failed: IDs are {doc_id_1} and {doc_id_2}", flush=True)
        return

    # --- Step 4: Vector DB Verification ---
    print("\n⏳ Waiting 5 seconds for background vectorization...", flush=True)
    await asyncio.sleep(5)

    print("\n3️⃣  Checking Vector Database...", flush=True)
    try:
        # Check Doc 1
        results1 = vector_store.collection.get(
            where={"doc_id": str(doc_id_1)}
        )
        count1 = len(results1['ids'])
        
        # Check Doc 2
        results2 = vector_store.collection.get(
            where={"doc_id": str(doc_id_2)}
        )
        count2 = len(results2['ids'])

        print(f"   - Doc {doc_id_1}: Found {count1} chunks")
        print(f"   - Doc {doc_id_2}: Found {count2} chunks")

        if count1 > 0 and count2 > 0:
            print("✅ Vector DB Verified: Both documents are indexed.", flush=True)
            
            # Optional: Check content
            text1 = results1['documents'][0]
            text2 = results2['documents'][0]
            if "APPLE" in text1 and "BANANA" in text2:
                 print("✅ Content Content Verified: Correct text in chunks.", flush=True)
            else:
                 print(f"⚠️ Content Warning: Text might be mixed? \nDoc1: {text1}\nDoc2: {text2}", flush=True)

        else:
            print("❌ Vector DB Failed: Missing chunks.", flush=True)

    except Exception as e:
        print(f"❌ Vector DB Check Error: {e}", flush=True)

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(verify_plugin_flow())
