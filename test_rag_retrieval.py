#!/usr/bin/env python3
"""
Test script to verify RAG knowledge base retrieval
Run this to ensure your vector store is retrieving the correct information
"""

from config import Config
from knowledge_base import FINANCIAL_KNOWLEDGE
from vector_store import VectorStoreManager
import os

def test_rag_retrieval():
    """Test if RAG is retrieving data from knowledge base"""

    print("="*70)
    print("🧪 RAG KNOWLEDGE BASE RETRIEVAL TEST")
    print("="*70)

    # Initialize components
    config = Config()
    vector_store = VectorStoreManager(config)

    # Check if vector store exists
    vector_store_path = os.path.join(config.VECTOR_STORE_PATH, "index.faiss")

    if os.path.exists(vector_store_path):
        print("\n✅ Vector store found, loading...")
        success = vector_store.load()
        if not success:
            print("❌ Failed to load, rebuilding...")
            vector_store.build_knowledge_base(FINANCIAL_KNOWLEDGE)
            vector_store.save()
    else:
        print("\n⚠️  Vector store not found, building new one...")
        vector_store.build_knowledge_base(FINANCIAL_KNOWLEDGE)
        vector_store.save()

    # Test queries
    test_queries = [
        "Explain Dollar-Cost Averaging",
        "What is diversification?",
        "Tell me about risk management",
        "How do I analyze stocks?"
    ]

    print("\n" + "="*70)
    print("RUNNING TEST QUERIES")
    print("="*70)

    for query in test_queries:
        print(f"\n📝 Query: '{query}'")
        print("-" * 70)

        results = vector_store.search(query, k=3)

        if not results:
            print("❌ NO RESULTS FOUND - RAG NOT WORKING!")
            continue

        print(f"✅ Found {len(results)} relevant chunks:\n")

        for i, result in enumerate(results, 1):
            metadata = result.get('metadata', {})
            category = metadata.get('category', 'Unknown')
            content = result.get('content', '')
            score = result.get('score', 0)

            print(f"  Result {i}:")
            print(f"    Category: {category}")
            print(f"    Relevance Score: {score:.4f}")
            print(f"    Content Preview:")
            print(f"    {content[:200]}...")
            print()

    # Specific test for Dollar-Cost Averaging
    print("\n" + "="*70)
    print("🎯 SPECIFIC TEST: Dollar-Cost Averaging Retrieval")
    print("="*70)

    dca_query = "Explain Dollar-Cost Averaging"
    results = vector_store.search(dca_query, k=5)

    if results:
        print(f"\n✅ SUCCESS! Retrieved {len(results)} chunks")

        # Check if the actual DCA example is in the results
        dca_found = False
        for result in results:
            content = result.get('content', '')
            if 'Dollar-Cost Averaging' in content or '$500 monthly' in content:
                dca_found = True
                print("\n✅ CONFIRMED: Found Dollar-Cost Averaging content!")
                print("\nFull content:")
                print("-" * 70)
                print(content)
                print("-" * 70)
                break

        if not dca_found:
            print("\n⚠️  WARNING: Retrieved results but specific DCA content not found")
            print("This might indicate embeddings are working but relevance ranking needs tuning")
    else:
        print("\n❌ FAILED: No results retrieved for DCA query")
        print("RAG system is NOT working properly")

    # Summary
    print("\n" + "="*70)
    print("📊 TEST SUMMARY")
    print("="*70)
    print(f"Vector Store Status: {'✅ Loaded' if vector_store.index else '❌ Not loaded'}")
    print(f"Number of documents indexed: {len(vector_store.documents)}")
    print(f"Knowledge base categories: {len(FINANCIAL_KNOWLEDGE)}")
    print("\nTo verify in your app:")
    print("1. Run the Streamlit app: streamlit run app.py")
    print("2. Click 'Test RAG' button in the sidebar")
    print("3. Ask: 'Explain Dollar-Cost Averaging'")
    print("4. Check terminal output for debug logs showing retrieved context")
    print("="*70)

if __name__ == "__main__":
    test_rag_retrieval()
