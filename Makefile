.PHONY: run test clean

# Run the application
run:
	python3 -m src.main

# Run all tests
test:
	python3 -m unittest discover -s tests -v

# Run tests with coverage (requires coverage package)
coverage:
	python3 -m coverage run -m unittest discover -s tests
	python3 -m coverage html

# Clean build artifacts
clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__
	rm -rf .coverage htmlcov/ .pytest_cache/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
