#!/bin/bash

set -e

PROJECT_ID=$(gcloud config get-value project)

echo "🚀 Creating FREE & IDEMPOTENT GCP resources for: $PROJECT_ID"
echo "--------------------------------------------------------------"


############################################
# 1. STORAGE BUCKETS (IDEMPOTENT)
############################################

echo "📦 Checking / Creating Storage buckets..."

create_bucket() {
  BUCKET=$1
  if gsutil ls -p $PROJECT_ID "gs://$BUCKET" >/dev/null 2>&1; then
    echo "✔ Bucket $BUCKET already exists. Skipping."
  else
    echo "➡ Creating bucket $BUCKET ..."
    gsutil mb -p $PROJECT_ID -l us-central1 "gs://$BUCKET"
  fi
}

create_bucket "$PROJECT_ID-test-bucket-1"
create_bucket "$PROJECT_ID-logs-bucket"

echo "📄 Uploading sample files..."

echo "hello world" > sample1.txt
echo "this is stale file" > sample2.txt

gsutil cp -n sample1.txt gs://$PROJECT_ID-test-bucket-1/
gsutil cp -n sample2.txt gs://$PROJECT_ID-logs-bucket/


############################################
# 2. BIGQUERY (IDEMPOTENT)
############################################

echo "📊 Checking / Creating BigQuery datasets..."

create_dataset() {
  DATASET_ID=$1

  # TRUE region-agnostic check
  if bq --project_id=$PROJECT_ID show --format=none "$PROJECT_ID:$DATASET_ID" >/dev/null 2>&1; then
    echo "✔ Dataset $DATASET_ID already exists. Skipping."
  else
    echo "➡ Creating dataset $DATASET_ID ..."
    bq --location=US --project_id=$PROJECT_ID mk "$DATASET_ID"
  fi
}

create_dataset "sample_ds"
create_dataset "logs_ds"

echo "📋 Checking / Creating BigQuery tables..."

create_table() {
  TABLE=$1
  SCHEMA=$2

  if bq show "$TABLE" >/dev/null 2>&1; then
    echo "✔ Table $TABLE already exists. Skipping."
  else
    echo "➡ Creating table $TABLE ..."
    bq mk --table "$TABLE" "$SCHEMA"
  fi
}

create_table "$PROJECT_ID:sample_ds.users" "name:STRING,age:INTEGER"
create_table "$PROJECT_ID:logs_ds.events" "event_name:STRING,timestamp:TIMESTAMP"

echo "✍️ Inserting sample rows (free)..."

bq query --use_legacy_sql=false "
INSERT INTO \`$PROJECT_ID.sample_ds.users\` (name, age)
SELECT 'John', 30
FROM UNNEST([1])
WHERE NOT EXISTS (
  SELECT 1 FROM \`$PROJECT_ID.sample_ds.users\` WHERE name = 'John'
)"

bq query --use_legacy_sql=false "
INSERT INTO \`$PROJECT_ID.logs_ds.events\` (event_name, timestamp)
SELECT 'login', TIMESTAMP('2023-10-10T10:00:00')
FROM UNNEST([1])
WHERE NOT EXISTS (
  SELECT 1 FROM \`$PROJECT_ID.logs_ds.events\`
  WHERE event_name = 'login'
)"


############################################
# 3. PUB/SUB (IDEMPOTENT)
############################################

echo "📨 Checking / Creating Pub/Sub topic & subscription..."

TOPIC="test-topic"
SUB="test-sub"

if gcloud pubsub topics list --format="value(name)" | grep -q "$TOPIC"; then
  echo "✔ Topic $TOPIC exists. Skipping."
else
  echo "➡ Creating topic $TOPIC ..."
  gcloud pubsub topics create "$TOPIC"
fi

if gcloud pubsub subscriptions list --format="value(name)" | grep -q "$SUB"; then
  echo "✔ Subscription $SUB exists. Skipping."
else
  echo "➡ Creating subscription $SUB ..."
  gcloud pubsub subscriptions create "$SUB" --topic="$TOPIC"
fi

echo "➡ Publishing sample messages..."
gcloud pubsub topics publish "$TOPIC" --message="hello"
gcloud pubsub topics publish "$TOPIC" --message="audit"



############################################
# 4. IAM (IDEMPOTENT)
############################################

echo "🔐 Checking / Creating service account..."

SA="auditor-test-sa@$PROJECT_ID.iam.gserviceaccount.com"

if gcloud iam service-accounts list --format="value(email)" | grep -q "$SA"; then
  echo "✔ Service account exists. Skipping."
else
  echo "➡ Creating service account..."
  gcloud iam service-accounts create auditor-test-sa \
    --display-name="Auditor Test SA"
fi

echo "🔐 Ensuring roles/viewer is attached..."

if gcloud projects get-iam-policy $PROJECT_ID \
  --flatten="bindings[].members" \
  --format="value(bindings.role)" \
  --filter="bindings.members:serviceAccount:$SA" | grep -q "roles/viewer"; then
  echo "✔ roles/viewer already attached. Skipping."
else
  echo "➡ Granting roles/viewer ..."
  gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$SA" \
    --role="roles/viewer"
fi



############################################
# 5. CLOUD RUN (IDEMPOTENT & FREE)
############################################

echo "🌐 Checking / Deploying Cloud Run service (no traffic → ₹0)..."

SERVICE="auditor-test-service"

if gcloud run services list --platform=managed --region=us-central1 \
  --format="value(metadata.name)" | grep -q "$SERVICE"; then
  echo "✔ Cloud Run service exists. Skipping."
else
  echo "➡ Deploying Cloud Run hello service..."
    gcloud run deploy $SERVICE \
    --image=gcr.io/cloudrun/hello \
    --platform=managed \
    --region=us-central1 \
    --quiet
    echo "✔ Cloud Run service deployed."
fi


############################################

echo "🎉 All free & idempotent resources created successfully!"
echo "You can now run: python main.py"
