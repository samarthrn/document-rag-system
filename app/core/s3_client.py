import boto3
import os
from botocore.exceptions import NoCredentialsError
from dotenv import load_dotenv  

load_dotenv() 
class S3Client:
    def __init__(self):
        # Load credentials from .env
        self.bucket_name = os.getenv("AWS_BUCKET_NAME")
        self.region = os.getenv("AWS_REGION", "us-east-1")
        self.access_key = os.getenv("AWS_ACCESS_KEY_ID")
        self.secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")

        # Initialize the connection
        try:
            self.s3 = boto3.client(
                's3',
                aws_access_key_id=self.access_key,
                aws_secret_access_key=self.secret_key,
                region_name=self.region
            )
            print("✅ S3 Client initialized successfully.")
        except Exception as e:
            print(f"❌ Failed to initialize S3 Client: {e}")
            self.s3 = None

    def upload_file(self, file_content: bytes, filename: str) -> str:
        """
        Uploads a file to S3 and returns the S3 URI (s3://bucket/filename).
        """
        if not self.s3 or not self.bucket_name:
            print("⚠️ S3 not configured. Skipping upload.")
            return f"local_storage/{filename}"

        try:
            print(f"☁️  Uploading {filename} to S3 bucket: {self.bucket_name}...")
            self.s3.put_object(
                Bucket=self.bucket_name,
                Key=filename,
                Body=file_content
            )
            # Return the S3 URI so we can store it in the database
            return f"s3://{self.bucket_name}/{filename}"
            
        except NoCredentialsError:
            print("❌ AWS Credentials missing.")
            return f"error/{filename}"
        except Exception as e:
            print(f"❌ S3 Upload Failed: {e}")
            return f"error/{filename}"