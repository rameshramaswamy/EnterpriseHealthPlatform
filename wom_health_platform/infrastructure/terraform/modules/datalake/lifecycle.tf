resource "aws_s3_bucket_lifecycle_configuration" "bucket_lifecycle" {
  bucket = aws_s3_bucket.raw_data.id

  rule {
    id     = "MoveRawToGlacier"
    status = "Enabled"

    filter {
      prefix = "raw/wearables/"
    }

    # After 30 days, move to cheap storage (Infrequent Access)
    transition {
      days          = 30
      storage_class = "STANDARD_IA"
    }

    # After 90 days, archive to Glacier (Deep Cold Storage)
    transition {
      days          = 90
      storage_class = "GLACIER"
    }

    # After 1 year, delete
    expiration {
      days = 365
    }
  }
}