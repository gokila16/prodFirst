"""
Seed learning tracks and their items.
Tracks are structured learning paths — each item is a concept to read about.
Content (the actual 5-min summary) is generated at recommendation time by the Read Agent.
Run: python data/seed_tracks.py
"""
import asyncio
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select, func
from database import AsyncSessionLocal
from models.track import Track, TrackItem

TRACKS = [
    {
        "title": "LLMs & Generative AI",
        "description": "From attention mechanisms to production-ready LLM applications. Thesis-relevant.",
        "tags": ["llm", "transformers", "genai", "nlp", "ml"],
        "items": [
            ("attention-mechanism", "The Attention Mechanism Explained"),
            ("transformer-architecture", "Transformer Architecture: Encoder-Decoder Deep Dive"),
            ("bert-explained", "BERT: Bidirectional Pre-training for NLP"),
            ("gpt-architecture", "GPT Architecture: Autoregressive Language Modeling"),
            ("fine-tuning-llms", "Fine-tuning vs Prompting: When to Use Each"),
            ("rag-retrieval-augmented-generation", "Retrieval-Augmented Generation (RAG)"),
            ("llm-agents-tool-use", "LLM Agents and Tool Use"),
            ("prompt-engineering", "Prompt Engineering Best Practices"),
            ("llm-evaluation", "Evaluating LLMs: Benchmarks and Human Evals"),
            ("llm-inference-optimization", "LLM Inference Optimization: Quantization and Batching"),
        ],
    },
    {
        "title": "Java Backend Patterns",
        "description": "Modern Java concurrency, reactive programming, and backend design patterns.",
        "tags": ["java", "concurrency", "backend", "spring"],
        "items": [
            ("java-virtual-threads", "Java 21 Virtual Threads and Project Loom"),
            ("completablefuture", "CompletableFuture: Async Programming in Java"),
            ("java-thread-pools", "Thread Pools and ExecutorService"),
            ("java-concurrent-collections", "Concurrent Collections: ConcurrentHashMap and Beyond"),
            ("reactive-programming-java", "Reactive Programming with Project Reactor"),
            ("java-locks-synchronization", "ReentrantLock vs Synchronized: Choosing the Right Tool"),
            ("java-memory-model", "Java Memory Model and Happens-Before"),
            ("spring-boot-patterns", "Spring Boot: Application Patterns and Best Practices"),
            ("java-streams-parallel", "Parallel Streams and ForkJoinPool"),
            ("grpc-java", "gRPC with Java: Building High-Performance APIs"),
        ],
    },
    {
        "title": "ML Systems & MLOps",
        "description": "Taking ML models from experiment to production. Bridges thesis research and engineering.",
        "tags": ["mlops", "ml-systems", "infrastructure", "ml"],
        "items": [
            ("experiment-tracking", "Experiment Tracking with MLflow and W&B"),
            ("feature-stores", "Feature Stores: What They Are and Why They Matter"),
            ("model-serving", "Model Serving: REST vs gRPC vs Batch Inference"),
            ("ml-pipelines", "Building Reproducible ML Pipelines"),
            ("data-versioning", "Data Versioning with DVC"),
            ("model-monitoring", "ML Model Monitoring: Detecting Drift in Production"),
            ("vector-databases", "Vector Databases: Pinecone, Weaviate, and pgvector"),
            ("ml-testing", "Testing ML Systems: Unit, Integration, and Shadow Tests"),
            ("distributed-training", "Distributed Training: Data Parallelism and Model Parallelism"),
            ("ml-infrastructure", "ML Infrastructure: GPUs, Spot Instances, and Cost Optimization"),
        ],
    },
]


async def seed():
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(func.count()).select_from(Track))
        count = result.scalar()

        if count > 0:
            print(f"Tracks table already has {count} rows — skipping seed.")
            return

        for track_data in TRACKS:
            track = Track(
                title=track_data["title"],
                description=track_data["description"],
                tags=track_data["tags"],
            )
            session.add(track)
            await session.flush()  # get track.id before adding items

            for position, (concept, title) in enumerate(track_data["items"], start=1):
                item = TrackItem(
                    track_id=track.id,
                    position=position,
                    concept=concept,
                    title=title,
                )
                session.add(item)

        await session.commit()
        total_items = sum(len(t["items"]) for t in TRACKS)
        print(f"Seeded {len(TRACKS)} tracks with {total_items} items.")


if __name__ == "__main__":
    asyncio.run(seed())
