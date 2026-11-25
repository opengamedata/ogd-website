build:
	docker build -t ogd-website:testing .

run:
	docker run -p 8000:8000 ogd-website:testing