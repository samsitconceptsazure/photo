package main
import rego.v1
deny contains "Hook image must use approved digest format" if {
 input.kind == "Job"
 c := input.spec.template.spec.containers[_]
 not regex.match("^.+@sha256:[a-f0-9]{64}$",c.image)
}
deny contains "Hook must run non-root and without token" if {
 input.kind == "Job"
 not input.spec.template.spec.automountServiceAccountToken == false
}
deny contains "Hook must run non-root and without privilege escalation" if {
 input.kind == "Job"
 c := input.spec.template.spec.containers[_]
 not c.securityContext.runAsNonRoot == true
}
deny contains "Hook privilege escalation prohibited" if {
 input.kind == "Job"
 c := input.spec.template.spec.containers[_]
 not c.securityContext.allowPrivilegeEscalation == false
}
deny contains "Hook requires bounded execution" if {
 input.kind == "Job"
 not input.spec.activeDeadlineSeconds <= 180
}
deny contains "Only PreSync/PostSync Jobs" if {
 input.kind == "Job"
 not input.metadata.annotations["argocd.argoproj.io/hook"] in {"PreSync","PostSync"}
}
deny contains "Private service required" if {
 input.kind == "Service"
 not input.spec.type == "ClusterIP"
}
deny contains "No ingress or secret in CD desired state" if {
 input.kind in {"Ingress","Secret","Namespace"}
}
