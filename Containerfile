FROM docker.io/library/python:3.13-slim-bookworm@sha256:f0fa218d5b06f9b9235024fa061cde2cb141f726de52134471053d2d9b5324a3
WORKDIR /opt/prod/mycount
COPY deployment/requirements.txt ./
RUN python -m pip install --no-cache-dir --require-hashes --only-binary=:all: -r requirements.txt
COPY mycount/ ./mycount/
USER 58321:58321
COPY deployment/check_image.py ./deployment/
ENTRYPOINT ["python", "-B"]
CMD ["-m", "mycount.server"]
