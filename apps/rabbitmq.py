from typing import Generator

import requests
import yaml

from transpire.utils import get_versions

name = "rabbitmq"

TOPOLOGY_OPERATOR_VERSION = "v1.15.0"


def objects() -> Generator[dict, None, None]:
    versions = get_versions(__file__)
    cluster_operator_version = versions[name]["version"]

    # <https://github.com/rabbitmq/cluster-operator>
    cluster_operator_url = f"https://github.com/rabbitmq/cluster-operator/releases/download/{cluster_operator_version}/cluster-operator.yml"
    yield from yaml.safe_load_all(requests.get(cluster_operator_url).text)

    # <https://github.com/rabbitmq/messaging-topology-operator>
    topology_operator_url = f"https://github.com/rabbitmq/messaging-topology-operator/releases/download/{TOPOLOGY_OPERATOR_VERSION}/messaging-topology-operator-with-certmanager.yaml"
    yield from yaml.safe_load_all(requests.get(topology_operator_url).text)

    # <https://www.rabbitmq.com/kubernetes/operator/using-operator.html>
    yield {
        "apiVersion": "rabbitmq.com/v1beta1",
        "kind": "RabbitmqCluster",
        "metadata": {"name": "rabbitmq"},
        "spec": {
            # <https://www.rabbitmq.com/kubernetes/operator/using-operator.html#vault-default-user>
            "secretBackend": {
                "vault": {
                    "role": "rabbitmq",
                    "annotations": {
                        "vault.hashicorp.com/template-static-secret-render-interval": "60s",
                        "vault.hashicorp.com/service": "https://vault.ocf.berkeley.edu/",
                    },
                    "defaultUserPath": "kvv2/data/rabbitmq/rabbitmq-admin-userpass",
                    "tls": {
                        "pkiIssuerPath": "pki/issue/rabbitmq",
                    },
                },
            },
        },
    }
