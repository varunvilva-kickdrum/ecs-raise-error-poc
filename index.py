import os
import sys
import boto3
import json
import traceback

def send_success(token, message):
    sf = boto3.client("stepfunctions")
    sf.send_task_success(
        taskToken=token,
        output=json.dumps({"status": "SUCCESS", "message": message})
    )
    sys.exit(0)

def send_failure(token, error, cause):
    sf = boto3.client("stepfunctions")
    sf.send_task_failure(taskToken=token, error=error, cause=cause)

def main():
    token = os.environ.get("TASK_TOKEN")
    if not token:
        print("No TASK_TOKEN provided.")
        sys.exit(1)

    message = os.environ.get("MESSAGE", "Hello from ECS Task!")
    fail = os.environ.get("FAIL", "false").lower() == "true"

    try:
        if fail:
            print(f"Simulating failure with message: {message}")
            # Intentionally raise an error
            raise RuntimeError(message)
        else:
            print(f"Simulating success with message: {message}")
            send_success(token, message)

    except Exception as e:
        # Inform Step Functions about the failure
        # Step Functions will handle publishing to SNS via error handling
        print("Caught exception, notifying Step Functions...")
        error_type = e.__class__.__name__
        error_message = str(e)
        send_failure(token, error_type, error_message)

        # Log full traceback for CloudWatch
        traceback.print_exc()

        # Exit with non-zero status to stop the container as 'failed'
        sys.exit(1)

if __name__ == "__main__":
    main()
