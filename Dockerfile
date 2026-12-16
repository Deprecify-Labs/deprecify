# The Deprecify dashboard, for a server your team shares.
#
#   docker build --build-arg VERSION=0.9.1 -t deprecify .
#   docker run --rm -p 127.0.0.1:8787:8787 -e DEPRECIFY_UI_PASSWORD -v "$PWD:/repo:ro" deprecify
#
# Mount the repository to show at /repo, read-only. The page needs a password of at least
# 12 characters, given in DEPRECIFY_UI_PASSWORD. Serve it to others over HTTPS, behind a
# reverse proxy: the container itself speaks plain HTTP.
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.11.26 /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never \
    PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml uv.lock README.md LICENSE NOTICE ./
COPY src ./src
# The version to report (`deprecify --version`): the image has no git history to read it from.
ARG VERSION=0.0.0
# The exact versions in uv.lock, without the test tools.
RUN SETUPTOOLS_SCM_PRETEND_VERSION="$VERSION" uv sync --locked --no-dev --extra ui --no-editable \
    && rm -r /usr/local/bin/uv src

RUN useradd --create-home --uid 10001 deprecify
USER deprecify
EXPOSE 8787
ENTRYPOINT ["deprecify", "ui", "/repo", "--host", "0.0.0.0", "--port", "8787", "--no-browser"]
