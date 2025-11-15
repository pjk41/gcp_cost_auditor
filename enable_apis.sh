#!/bin/bash

# Read project IDs from config.yaml
PROJECTS=$(yq '.projects[]' config.yaml)

if [ -z "$PROJECTS" ]; then
  echo "No projects found in config.yaml"
  exit 1
fi

APIS=(
  compute.googleapis.com
  storage.googleapis.com
  bigquery.googleapis.com
  sqladmin.googleapis.com
  iam.googleapis.com
  cloudresourcemanager.googleapis.com
  monitoring.googleapis.com
  container.googleapis.com
  run.googleapis.com
  pubsub.googleapis.com
)

for PROJECT_ID in $PROJECTS; do
  echo "🌐 Enabling APIs for project: $PROJECT_ID"

  for API in "${APIS[@]}"; do
    echo "➡ Enabling $API ..."
    gcloud services enable $API --project="$PROJECT_ID"
  done

  echo "✔ APIs enabled for $PROJECT_ID"
done
