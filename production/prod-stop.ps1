$cluster = "pathon-cluster"
$region = "us-east-2"
$tasks = aws ecs list-tasks --cluster $cluster --region $region | ConvertFrom-Json

foreach ($taskArn in $tasks.taskArns) {
    aws ecs stop-task --cluster $cluster --task $taskArn --region $region
}
