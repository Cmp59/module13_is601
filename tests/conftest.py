# tests/conftest.py

import subprocess
import sys
import time
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright
import requests
import os

@pytest.fixture(scope='session')
def fastapi_server():
    """
    Fixture to start the FastAPI server before E2E tests and stop it after tests complete.
    """
    # Get the project root (two levels up from tests/ directory)
    project_root = Path(__file__).resolve().parents[1]
    
    # Set environment variables for the server
    env = os.environ.copy()
    env['DATABASE_URL'] = env.get('TEST_DATABASE_URL', 'postgresql+psycopg://postgres:postgres@localhost:5432/fastapi_test')
    
    # Start FastAPI server using uvicorn
    fastapi_process = subprocess.Popen(
        [sys.executable, '-m', 'uvicorn', 'main:app', '--host', '0.0.0.0', '--port', '8000'],
        cwd=project_root,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    
    # Define the URL to check if the server is up
    server_url = 'http://localhost:8000/health'
    
    # Wait for the server to start by polling the health endpoint
    timeout = 30  # seconds
    start_time = time.time()
    server_up = False
    
    print("Starting FastAPI server...")
    
    while time.time() - start_time < timeout:
        try:
            response = requests.get(server_url)
            if response.status_code in [200, 503]:  # 503 means DB not ready yet, but server is running
                server_up = True
                print("FastAPI server is up and running.")
                # Wait a bit more for DB to be ready
                time.sleep(2)
                break
        except requests.exceptions.ConnectionError:
            pass
        time.sleep(1)
    
    if not server_up:
        fastapi_process.terminate()
        raise RuntimeError("FastAPI server failed to start within timeout period.")
    
    yield
    
    # Terminate FastAPI server
    print("Shutting down FastAPI server...")
    fastapi_process.terminate()
    fastapi_process.wait()
    print("FastAPI server has been terminated.")

@pytest.fixture(scope="session")
def playwright_instance_fixture():
    """
    Fixture to manage Playwright's lifecycle.
    """
    with sync_playwright() as p:
        yield p

@pytest.fixture(scope="session")
def browser(playwright_instance_fixture):
    """
    Fixture to launch a browser instance.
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
