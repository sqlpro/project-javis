.PHONY: init

init:
	brew install portaudio

install:
	python3 -m pip install -r requirements.txt

# 캐시 제거
clean:
	find . -type d -name "__pycache__" -exec rm -r {} +

run:
	python3 -m stt.main
