.PHONY: all deps

all: clean deps run

run:
# 	python3 main.py
	.venv/bin/python main.py

deps:
	python3 -m venv .venv
# 	source .venv/bin/activate
# 	pip install --upgrade pip
# 	pip install rawpy imageio
	.venv/bin/pip3 install --upgrade pip
	.venv/bin/pip3 install rawpy imageio

clean:
	rm -rf .venv