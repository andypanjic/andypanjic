"""Kubernetes docs diagrams (CC BY 4.0) and Temporal docs diagrams (MIT): system architecture references."""
from ._repo import Repo

SOURCE = "k8s_docs"
DOMAINS = ["diagrams"]
K8S = {"static/images/docs/components-of-kubernetes.svg": "Control plane vs nodes; the archetypal cluster architecture diagram.",
       "static/images/docs/kubernetes-cluster-architecture.svg": "Cluster architecture overview.",
       "static/images/docs/ingress.svg": "Ingress routing; hub-and-spoke traffic pattern.",
       "static/images/docs/services-iptables-overview.svg": "Service networking internals."}
TEMPORAL = {"static/diagrams/basic-platform-topology-cloud.svg": "Platform topology: client, service, workers.",
            "static/diagrams/activity-execution.svg": "Sequence of an activity execution.",
            "static/diagrams/codec-server.svg": "Codec server data flow."}


def collect(ctx):
    k = Repo(ctx, "kubernetes/website")
    for rel, note in K8S.items():
        if repo_ok(k, rel) and ctx.remaining("diagrams") > 0:
            yield k.candidate(rel, title=f"Kubernetes docs: {rel.split('/')[-1][:-4].replace('-', ' ')}", domain="diagrams", subtype="system-architecture", license="CC-BY-4.0",
                              author="The Kubernetes Authors", pattern="network", scale="n/a", applies_to=["architecture"], notes=note, source_name="Kubernetes documentation")
    t = Repo(ctx, "temporalio/documentation")
    for rel, note in TEMPORAL.items():
        if repo_ok(t, rel) and ctx.remaining("diagrams") > 0:
            yield t.candidate(rel, title=f"Temporal docs: {rel.split('/')[-1][:-4].replace('-', ' ')}", domain="diagrams", subtype="system-architecture", license="MIT",
                              author="Temporal Technologies", pattern="flow" if "execution" in rel else "network", scale="n/a", applies_to=["architecture"], notes=note,
                              source_name="Temporal documentation")


def repo_ok(repo, rel):
    return repo.exists(rel)
