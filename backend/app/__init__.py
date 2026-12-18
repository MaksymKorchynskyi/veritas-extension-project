"""VERITAS backend: a hybrid AI pipeline that assesses the credibility of news articles.

The FastAPI application in `app.main` receives articles parsed by the browser extension,
runs them through LLM agents and web cross-verification (`app.services.pipeline`) and
scores them with the Beta Reputation System (`app.services.scoring`).
"""
