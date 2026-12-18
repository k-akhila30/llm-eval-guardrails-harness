.PHONY: install test eval compare benchmark api dashboard
install:
	pip install -e ".[dev]"
test:
	pytest -q
eval:
	llm-eval run --model mock-good --run-id baseline-good
	llm-eval run --model mock-weak --run-id candidate-weak
compare:
	llm-eval compare reports/baseline-good.json reports/candidate-weak.json
benchmark:
	llm-eval benchmark
api:
	uvicorn llm_eval_harness.api:app --port 8000
dashboard:
	streamlit run app/streamlit_app.py
