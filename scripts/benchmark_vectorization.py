import time
import sys
import os
import uuid
import random
import string

# Ensure app module can be imported
sys.path.append(os.getcwd())

from app.services.vector_store import vector_store

def generate_dummy_text(length):
    """Generates random text of approximate length."""
    # Using a mix of Chinese and English to simulate real content
    chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789，。！？的了一是"
    return "".join(random.choice(chars) for _ in range(length))

def generate_chunks(num_chunks, chunk_size=800):
    chunks = []
    base_doc_id = str(uuid.uuid4())
    for i in range(num_chunks):
        text = generate_dummy_text(chunk_size)
        chunks.append({
            "id": f"{base_doc_id}_{i}",
            "text": text,
            "metadata": {
                "doc_id": base_doc_id,
                "source_url": "http://benchmark.test",
                "title": f"Benchmark Chunk {i}"
            }
        })
    return chunks

def run_benchmark(num_chunks):
    print(f"\n--- Benchmarking with {num_chunks} chunks (approx {num_chunks * 800} chars) ---")
    
    chunks = generate_chunks(num_chunks)
    
    start_time = time.time()
    try:
        # ChromaDB add will trigger embedding generation
        vector_store.add_documents(chunks)
        end_time = time.time()
        
        duration = end_time - start_time
        chars_total = num_chunks * 800
        chars_per_sec = chars_total / duration if duration > 0 else 0
        chunks_per_sec = num_chunks / duration if duration > 0 else 0
        
        print(f"✅ Success!")
        print(f"Total Time: {duration:.2f} seconds")
        print(f"Speed: {chars_per_sec:.2f} chars/sec")
        print(f"Speed: {chunks_per_sec:.2f} chunks/sec")
        if chars_per_sec > 0:
            print(f"Estimated time for 100k chars (~125 chunks): {100000 / chars_per_sec:.2f} seconds")
        
    except Exception as e:
        print(f"❌ Failed: {e}")

if __name__ == "__main__":
    print("🚀 Starting Vector Database Benchmark")
    print("Note: This tests Network Latency (SiliconFlow API) + Database I/O (ChromaDB)")
    
    # Warmup / Small batch
    run_benchmark(1)
    
    # Medium batch
    run_benchmark(10)
    
    # Large batch
    run_benchmark(50) 
