import secrets

from transpire import helm, surgery
from transpire.utils import get_versions

name = "harbor"

harbor_registry_password = secrets.token_urlsafe(16)
values = {
    "expose": {
        "type": "ingress",
        "tls": {
            "enabled": True,
            "certSource": "secret",
        },
        "ingress": {
            "className": "contour",
            "hosts": {
                "core": "harbor.ocf.berkeley.edu",
            },
            "annotations": {
                "cert-manager.io/cluster-issuer": "letsencrypt",
                "kubernetes.io/tls-acme": "true",
            },
        },
    },
    "externalURL": "https://harbor.ocf.berkeley.edu",
    "harborAdminPassword": secrets.token_urlsafe(24),
    "registry": {
        "credentials": {
            "username": "harbor_registry_user",
            "password": harbor_registry_password,
            "htpasswdString": f"harbor_registry_user:{harbor_registry_password}",
        },
    },
    "database": {
        "type": "internal",
        "internal": {
            "password": secrets.token_urlsafe(24),
        },
    },
}


def strip_secret_checksum(m):
    """
    Bludgeon all checksum annotations for secrets since they are managed in
    vault, and the chart autogenerates certificates which change each run
    """
    # spec.template.metadata.annotations['checksum/secret*']
    annotations = surgery.delve(m, ("spec", "template", "metadata", "annotations"))
    if annotations is not None:
        for key, value in list(annotations.items()):
            if key.startswith("checksum/secret"):
                del annotations[key]
    return m


def objects():
    yield from [
        strip_secret_checksum(m)
        for m in helm.build_chart_from_versions(
            name="harbor",
            versions=get_versions(__file__),
            values=values,
        )
    ]
