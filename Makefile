build:
	docker build -t ogd-website:testing .

run:
	docker run -p 8080:8080 ogd-website:testing