"""Test script to verify ChromaDB works correctly."""

import chromadb


def test_chromadb():
    # Create a persistent client (same as we'll use in the real app)
    client = chromadb.PersistentClient(path="./chroma_db")

    # Create a test collection
    collection = client.get_or_create_collection(name="test_collection")
    print(f"Created collection: {collection.name}")

    # Add test documents
    collection.add(
        documents=[
            "Our enterprise pricing starts at $25,000 per project with monthly milestone billing.",
            "Apex Consulting specializes in digital transformation and cloud migration.",
            "The project timeline for Phase 1 is typically 6-8 weeks with weekly check-ins.",
            "Our team includes certified AWS and Azure architects with 10+ years experience.",
        ],
        metadatas=[
            {"source": "pricing_sheet.pdf", "doc_type": "Reference"},
            {"source": "company_overview.pdf", "doc_type": "SOP"},
            {"source": "project_template.pdf", "doc_type": "Template"},
            {"source": "team_bios.pdf", "doc_type": "Reference"},
        ],
        ids=["test_1", "test_2", "test_3", "test_4"],
    )
    print(f"Added {collection.count()} documents to collection")

    # Query the collection
    results = collection.query(
        query_texts=["What is the pricing for enterprise clients?"],
        n_results=2,
    )
    print("\nQuery: 'What is the pricing for enterprise clients?'")
    print("Top results:")
    for i, (doc, meta, dist) in enumerate(
        zip(results["documents"][0], results["metadatas"][0], results["distances"][0])
    ):
        print(f"  {i + 1}. [{meta['source']}] (distance: {dist:.4f})")
        print(f"     {doc}")

    # Clean up test collection
    client.delete_collection("test_collection")
    print("\nTest collection cleaned up.")
    print("ChromaDB is working!")


if __name__ == "__main__":
    test_chromadb()
