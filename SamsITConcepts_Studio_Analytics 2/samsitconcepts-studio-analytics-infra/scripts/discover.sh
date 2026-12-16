#!/usr/bin/env bash
# Read-only discovery by default; no cloud query without explicit profile, account and consent.
set -euo pipefail
if [[ "${1:-}" != "--read-only" ]]; then
  echo "No cloud calls. To discover approved sandbox: set AWS_PROFILE, EXPECTED_SANDBOX_ACCOUNT and run $0 --read-only"
  exit 0
fi
: "${AWS_PROFILE:?Set named sandbox AWS profile}"
: "${EXPECTED_SANDBOX_ACCOUNT:?Set approved sandbox account ID}"
[[ "$EXPECTED_SANDBOX_ACCOUNT" =~ ^[0-9]{12}$ ]] || { echo "Invalid expected account"; exit 1; }
export AWS_REGION="${AWS_REGION:-us-east-1}" AWS_DEFAULT_REGION="${AWS_REGION:-us-east-1}" AWS_PAGER=""
id=$(aws sts get-caller-identity --query Account --output text)
[[ "$id" == "$EXPECTED_SANDBOX_ACCOUNT" ]] || { echo "Account mismatch; stopping"; exit 1; }
echo "Approved sandbox account matched. Do not commit inventory."
aws ec2 describe-vpcs --query 'Vpcs[].{Vpc:VpcId,Cidr:CidrBlock}'
aws eks list-clusters
aws ecr describe-repositories --query 'repositories[].{Name:repositoryName,Mutability:imageTagMutability}'
aws rds describe-db-clusters --query 'DBClusters[].{Status:Status,Engine:Engine,IAM:IAMDatabaseAuthenticationEnabled}'
aws elbv2 describe-load-balancers --query 'LoadBalancers[].{Type:Type,Scheme:Scheme,State:State.Code}'
