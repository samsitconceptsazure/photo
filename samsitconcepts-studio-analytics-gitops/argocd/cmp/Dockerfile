# syntax=docker/dockerfile:1
# Mandatory independently approved digest-qualified Python 3.12 linux/amd64 base.
ARG PYTHON_BASE
FROM ${PYTHON_BASE}
ARG PYTHON_BASE
RUN case "$PYTHON_BASE" in *@sha256:*) ;; *) exit 2;; esac
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp
COPY requirements-render.lock /tmp/requirements-render.lock
RUN python3 -m pip install --no-cache-dir --only-binary=:all: --require-hashes -r /tmp/requirements-render.lock
COPY tools /opt/tools
RUN cd /opt/tools && sha256sum -c SHA256SUMS && install -m 0755 kustomize cosign /usr/local/bin/ && rm -r /opt/tools
COPY gitops /opt/studio/gitops
COPY app /opt/studio/app
COPY plugin.yaml /home/argocd/cmp-server/config/plugin.yaml
RUN chmod -R a-w /opt/studio /home/argocd/cmp-server/config && chmod -R a+rX /opt/studio /home/argocd/cmp-server/config
USER 999:999
ENTRYPOINT ["/var/run/argocd/argocd-cmp-server"]
