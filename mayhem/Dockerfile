# syntax=docker/dockerfile:1.7
#
# Commit image for dnslib (pure Python, no dependencies) on the org base image. Adds atheris (the
# libFuzzer engine for Python) at the system level; build.sh then compiles the ELF launchers.
#
#   DOCKER_BUILDKIT=1 docker build -f mayhem/Dockerfile --build-arg COMMIT=$(git rev-parse HEAD) -t dnslib-commit:test .
FROM ghcr.io/savantenvs/base:20261023

ARG COMMIT
ARG REPO_URL
ARG SOURCE_DATE_EPOCH
ARG SANITIZER_FLAGS
ARG COVERAGE_FLAGS=
ARG MAYHEM_JOBS=

# atheris builds against the base's clang/libFuzzer; installed system-wide (not under a $HOME) so
# every identity (mayhem, sandbox) finds it. dnslib itself needs no install: the launchers put
# /mayhem on PYTHONPATH, so an edited source tree is what runs.
USER root
RUN [ -n "$SOURCE_DATE_EPOCH" ] && repro-sources-list.sh || true ; \
    pip install --no-cache-dir --break-system-packages atheris==3.1.0 \
 && python3 -c "import atheris"

USER mayhem
WORKDIR /mayhem
COPY --chown=2000:2000 . /mayhem

RUN bash mayhem/build.sh

RUN if [ -f mayhem/test.sh ]; then bash mayhem/test.sh; else echo "no mayhem/test.sh"; fi

LABEL org.opencontainers.image.source="${REPO_URL}" \
      org.opencontainers.image.revision="${COMMIT}" \
      rlenv.tier="commit" \
      rlenv.source_date_epoch="${SOURCE_DATE_EPOCH}" \
      rlenv.user="mayhem"

USER mayhem
WORKDIR /mayhem
