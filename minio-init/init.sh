#!/bin/sh

# Wait for MinIO to be ready
echo "Waiting for MinIO to be ready..."
until mc alias set minio http://minio:9000 minioadmin minioadmin; do
  echo "MinIO not ready yet, retrying in 5 seconds..."
  sleep 5
done

echo "MinIO is ready, creating bucket..."

# Create the iceberg-data bucket if it doesn't exist
mc mb --ignore-existing minio/iceberg-data

# Set bucket policy to allow public access
mc policy set download minio/iceberg-data

echo "Bucket iceberg-data created successfully"

# Exit successfully instead of keeping the container running
exit 0
