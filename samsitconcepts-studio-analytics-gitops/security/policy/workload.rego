package main
import rego.v1

deny contains msg if {
  input.kind == "Deployment"
  c := input.spec.template.spec.containers[_]
  not regex.match("^.+@sha256:[a-f0-9]{64}$", c.image)
  msg := sprintf("Container %s requires a digest", [c.name])
}
deny contains msg if {
  input.kind == "Deployment"
  c := input.spec.template.spec.containers[_]
  not c.securityContext.runAsNonRoot == true
  msg := sprintf("Container %s must run as non-root", [c.name])
}
deny contains "Backend must be ClusterIP" if {
  input.kind == "Service"
  input.metadata.namespace == "api"
  object.get(input.spec,"type","ClusterIP") != "ClusterIP"
}
deny contains "Backend ingress is prohibited" if {
  input.kind == "Ingress"
  input.metadata.namespace == "api"
}

# M05: additionally cover environment-suffixed private namespaces.
deny contains "Environment backend must be ClusterIP and cannot have external IPs" if {
  input.kind == "Service"
  regex.match("^api(-dev|-qa)?$", input.metadata.namespace)
  object.get(input.spec,"type","ClusterIP") != "ClusterIP"
}
deny contains "Environment backend external IPs prohibited" if {
  input.kind == "Service"
  regex.match("^api(-dev|-qa)?$", input.metadata.namespace)
  count(object.get(input.spec,"externalIPs",[])) > 0
}
deny contains "Environment backend ingress prohibited" if {
  input.kind == "Ingress"
  regex.match("^api(-dev|-qa)?$", input.metadata.namespace)
}
deny contains "Host network prohibited for Studio Analytics workloads" if {
  input.kind == "Deployment"
  object.get(input.spec.template.spec,"hostNetwork",false)
}
deny contains msg if {
  input.kind == "Deployment"
  startswith(input.metadata.name,"studio-analytics-")
  c := input.spec.template.spec.containers[_]
  not c.securityContext.allowPrivilegeEscalation == false
  msg := sprintf("Container %s must disable privilege escalation", [c.name])
}
deny contains msg if {
  input.kind == "Deployment"
  startswith(input.metadata.name,"studio-analytics-")
  c := input.spec.template.spec.containers[_]
  not c.securityContext.readOnlyRootFilesystem == true
  msg := sprintf("Container %s must have read-only root", [c.name])
}
