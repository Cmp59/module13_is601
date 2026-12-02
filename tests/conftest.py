# tests/conftest.py

import subprocess
import sys
import time
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright
import requests
import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

@pytest.fixture(scope='session')
def fastapi_server():
    """
    Fixture to start the FastAPI server before E2E tests and stop it after tests complete.
    """
    # Get the project root (two levels up from tests/ directory)
    project_root = Path(__file__).resolve().parents[1]
    
    # Set environment variables for the server
    env = os.environ.copy()
    database_url = env.get('TEST_DATABASE_URL', 'postgresql+psycopg://postgres:postgres@localhost:5432/fastapi_test')
    env['TEST_DATABASE_URL'] = database_url
    env['DATABASE_URL'] = database_url
    
    # Import and clear the get_engine cache to ensure it uses the new environment
    # This must be done BEFORE starting the server
    try:
        from app.database import get_engine
        get_engine.cache_clear()
    except (ImportError, AttributeError):
        pass
    
    # Start FastAPI server using uvicorn
    fastapi_process = subprocess.Popen(
        [sys.executable, '-m', 'uvicorn', 'main:app', '--host', '0.0.0.0', '--port', '8000'],
        cwd=project_root,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    
    # Define the URL to check if the server is up
    server_url = 'http://localhost:8000/health'
    
    # Wait for the server to start by polling the health endpoint
    timeout = 60  # seconds - increased timeout
    start_time = time.time()
    server_up = False
    attempts = 0
    
    print("Starting FastAPI server...")
    
    while time.time() - start_time < timeout:
        attempts += 1
        try:
            response = requests.get(server_url, timeout=2)
            # Accept 200 (OK) or 503 (Service Unavailable due to DB not ready)
            if response.status_code in [200, 503]:
                server_up = True
                print(f"FastAPI server is responding (status: {response.status_code})")
                # For 503, wait a bit more for DB to become ready
                if response.status_code == 503:
                    print("Database not ready yet, waiting...")
                    time.sleep(3)
                break
        except requests.exceptions.ConnectionError as e:
            if attempts % 10 == 0:
                print(f"Waiting for server to start... (attempt {attempts})")
        except requests.exceptions.Timeout:
            if attempts % 10 == 0:
                print(f"Server timeout, retrying... (attempt {attempts})")
        except Exception as e:
            if attempts % 10 == 0:
                print(f"Error checking server: {e}")
        
        time.sleep(1)
    
    if not server_up:
        # Read process output for debugging
        stdout, stderr = fastapi_process.communicate(timeout=5)
        print("Server startup failed!")
        print("STDOUT:", stdout.decode() if stdout else "None")
        print("STDERR:", stderr.decode() if stderr else "None")
        fastapi_process.terminate()
        raise RuntimeError(f"FastAPI server failed to start within {timeout} seconds")
    
    # Wait for database to be truly ready by checking if we can query the users table
    db_ready = False
    db_attempts = 0
    db_start = time.time()
    db_timeout = 30
    
    while time.time() - db_start < db_timeout:
        db_attempts += 1
        try:
            engine = create_engine(database_url)
            with Session(engine) as session:
                session.execute(text("SELECT 1"))
                session.commit()
                db_ready = True
                print("Database is ready for queries")
                break
        except Exception as e:
            if db_attempts % 5 == 0:
                print(f"Waiting for database readiness... (attempt {db_attempts}): {e}")
            time.sleep(1)
    
    if not db_ready:
        print("Database failed to become ready!")
        fastapi_process.terminate()
        raise RuntimeError(f"Database failed to become ready within {db_timeout} seconds")
    
    print("FastAPI server and database are ready for E2E tests")
    
    yield
    
    # Terminate FastAPI server
    print("Shutting down FastAPI server...")
    fastapi_process.terminate()
    try:
        fastapi_process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        fastapi_process.kill()
    print("FastAPI server has been terminated.")

@pytest.fixture(scope="session")
def playwright_instance_fixture():
    """
    Fixture to manage Playwright's lifecycle.
    """
    with sync_playwright() as p:
        yield p

@pytest.fixture(scope="session")
def browser(playwright_instance_fixture, fastapi_server):
    """
    Fixture to launch a browser instance.
    Depends on fastapi_server to ensure server is running before browser tests.
    """
    browser = playwright_instance_fixture.chromium.launch(headless=True)
    yield browser
    browser.close()

@pytest.fixture(scope="function")
def page(browser):
    """
    Fixture to create a new page for each test.
    """
    page = browser.new_page()
    yield page
    page.close()
