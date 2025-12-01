"""
Integration tests for Docker setup verification.

These tests verify that all Docker services are running correctly
and can be accessed from the application.
"""

import pytest
import asyncpg
import redis.asyncio as redis
import httpx
from typing import Optional


@pytest.mark.asyncio
async def test_postgresql_connection():
    """Test PostgreSQL database connection."""
    try:
        conn = await asyncpg.connect(
            host="localhost",
            port=5432,
            user="postgres",
            password="postgres",
            database="ai_ocr"
        )
        version = await conn.fetchval("SELECT version();")
        assert version is not None
        assert "PostgreSQL" in version
        await conn.close()
    except Exception as e:
        pytest.fail(f"PostgreSQL connection failed: {e}")


@pytest.mark.asyncio
async def test_postgresql_schema():
    """Test that database schema is created correctly."""
    try:
        conn = await asyncpg.connect(
            host="localhost",
            port=5432,
            user="postgres",
            password="postgres",
            database="ai_ocr"
        )
        
        # Check tables exist
        tables = await conn.fetch("""
            SELECT tablename 
            FROM pg_tables 
            WHERE schemaname = 'public' 
            ORDER BY tablename;
        """)
        
        table_names = [row['tablename'] for row in tables]
        assert 'invoices' in table_names
        assert 'invoice_line_items' in table_names
        assert 'processing_logs' in table_names
        assert 'users' in table_names
        
        await conn.close()
    except Exception as e:
        pytest.fail(f"Schema verification failed: {e}")


@pytest.mark.asyncio
async def test_postgresql_default_user():
    """Test that default admin user is created."""
    try:
        conn = await asyncpg.connect(
            host="localhost",
            port=5432,
            user="postgres",
            password="postgres",
            database="ai_ocr"
        )
        
        user = await conn.fetchrow(
            "SELECT username, role FROM users WHERE username = $1",
            "admin"
        )
        
        assert user is not None
        assert user['username'] == 'admin'
        assert user['role'] == 'admin'
        
        await conn.close()
    except Exception as e:
        pytest.fail(f"Default user check failed: {e}")


@pytest.mark.asyncio
async def test_redis_connection():
    """Test Redis connection."""
    try:
        r = redis.Redis(
            host="localhost",
            port=6379,
            db=0,
            decode_responses=True
        )
        result = await r.ping()
        assert result is True
        await r.close()
    except Exception as e:
        pytest.fail(f"Redis connection failed: {e}")


@pytest.mark.asyncio
async def test_redis_operations():
    """Test Redis basic operations."""
    try:
        r = redis.Redis(
            host="localhost",
            port=6379,
            db=0,
            decode_responses=True
        )
        
        # Test SET/GET
        await r.set("test_key", "test_value")
        value = await r.get("test_key")
        assert value == "test_value"
        
        # Test DELETE
        await r.delete("test_key")
        value = await r.get("test_key")
        assert value is None
        
        await r.close()
    except Exception as e:
        pytest.fail(f"Redis operations failed: {e}")


@pytest.mark.asyncio
async def test_minio_health():
    """Test MinIO health endpoint."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://localhost:9000/minio/health/live",
                timeout=5.0
            )
            assert response.status_code == 200
    except Exception as e:
        pytest.fail(f"MinIO health check failed: {e}")


@pytest.mark.asyncio
async def test_ollama_api():
    """Test Ollama API endpoint."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://localhost:11434/api/tags",
                timeout=10.0
            )
            assert response.status_code == 200
            data = response.json()
            assert "models" in data
    except Exception as e:
        pytest.fail(f"Ollama API check failed: {e}")


@pytest.mark.asyncio
async def test_ollama_model_list():
    """Test Ollama model listing (may be empty)."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://localhost:11434/api/tags",
                timeout=10.0
            )
            assert response.status_code == 200
            data = response.json()
            # Models may be empty, that's OK
            assert isinstance(data.get("models", []), list)
    except Exception as e:
        pytest.fail(f"Ollama model list failed: {e}")

