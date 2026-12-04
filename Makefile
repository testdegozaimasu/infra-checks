.PHONY: install lint test test-uptime test-ranking test-outreach test-publish test-i18n test-validation test-indexing report clean

install:
	pip install -r requirements.txt

lint:
	python3 -c "import py_compile; py_compile.compile('site_audit.py', doraise=True)"

test:
	pytest tests/ -v --tb=short

test-uptime:
	pytest tests/test_uptime.py -v --tb=short

test-ranking:
	pytest tests/test_ranking.py -v --tb=short

test-outreach:
	pytest tests/test_outreach.py -v --tb=short

test-publish:
	pytest tests/test_publish.py -v --tb=short

test-i18n:
	pytest tests/test_i18n.py -v --tb=short

test-validation:
	pytest tests/test_validation.py -v --tb=short

test-indexing:
	pytest tests/test_indexing.py -v --tb=short

report:
	python3 site_audit.py --status

clean:
	rm -rf logs/ results/ __pycache__/ tests/__pycache__/ .pytest_cache/
