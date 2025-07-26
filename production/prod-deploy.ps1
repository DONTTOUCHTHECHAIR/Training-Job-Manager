$region = "us-east-2"
$accountId = "515517371404"
$repo = "personal/pathon-manager"
$imageTag = "latest"
$taskDefName = "fastapi-task"
$cluster = "pathon-cluster"

docker build -t "$repo`:$imageTag" -f ../.devcontainer/Dockerfile ..

$fullImageUri = "$accountId.dkr.ecr.$region.amazonaws.com/$repo`:$imageTag"
docker tag "$repo`:$imageTag" $fullImageUri

aws ecr get-login-password --region $region | docker login --username AWS --password-stdin "$accountId.dkr.ecr.$region.amazonaws.com"

$taskDef = aws ecs register-task-definition --cli-input-json file://task-def.json --region $region | ConvertFrom-Json

docker push $fullImageUri

$taskDefRevision = "$($taskDef.taskDefinition.family):$($taskDef.taskDefinition.revision)"

$runTaskRaw = aws ecs run-task `
  --cluster $cluster `
  --launch-type FARGATE `
  --network-configuration "awsvpcConfiguration={subnets=[subnet-07e374c53d927bd65],securityGroups=[sg-0fe77a3e1fc10e052],assignPublicIp=ENABLED}" `
  --task-definition $taskDefRevision `
  --region $region

$runTask = $runTaskRaw | ConvertFrom-Json

if (-not $runTask.tasks -or $runTask.tasks.Count -eq 0) {
  Write-Error "No tasks started. Output was: $runTaskRaw"
  exit 1
}

$taskArn = $runTask.tasks[0].taskArn

Start-Sleep -Seconds 10

$taskDesc = aws ecs describe-tasks --cluster $cluster --tasks $taskArn --region $region | ConvertFrom-Json

$eniId = $taskDesc.tasks[0].attachments[0].details | Where-Object { $_.name -eq "networkInterfaceId" } | Select-Object -ExpandProperty value

$eniDesc = aws ec2 describe-network-interfaces --network-interface-ids $eniId --region $region | ConvertFrom-Json

$publicIp = $eniDesc.NetworkInterfaces[0].Association.PublicIp

aws ecs list-tasks --cluster pathon-cluster --region us-east-2

Write-Output "Public IP: $publicIp"
