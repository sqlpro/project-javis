.PHONY: init install clean run restart

init:
	brew install portaudio

install:
	python3 -m pip install -r requirements.txt

# 캐시 제거
clean:
	find . -type d -name "__pycache__" -exec rm -r {} +

run:
	source .venv/bin/activate && python3 -m app.main

restart:
	python3 restart.py
