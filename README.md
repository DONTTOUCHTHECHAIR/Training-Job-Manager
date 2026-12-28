# Training Job Manager

## Overview
This is a full-stack application which is made to manage AI/ML training jobs and make it easy to do. It supports job submission, queuing, execution, and status tracking. The example frontend is available at [training-job-manager.jamescarnegie.dev](https://training-job-manager.jamescarnegie.dev)
 but the backend is unavailable as it uses my AWS credits. This was created as an interview project in three days. Looking back on this, I should have added tests, improved the frontend UI, and created several models rather than just one.

## Architecture
### Frontend:
- Built with Next.js, shadcn, and Tailwind
- Features a dashboard and a job submission page
- Clerk sign in works but there's no authentication on the backend
### Backend:
- FastAPI server hosted on AWS ECS (Fargate)
- Provides REST API endpoints for job submission, status retrieval, and deletion.
### Queue:
- AWS SQS is used. Jobs are irst queued when clients send a job submission request
- Jobs exit the queue only upon being completed or failing
### Training Service:
- Modal is used for serverless job execution right now
- Each job can be set to be processed anywhere (Modal, local machine, etc)
### Database:
- Supabase stores job metadate and status updates
- Supabase also stores the AI models after they are done being trained

View the docs [here](https://github.com/DONTTOUCHTHECHAIR/Training-Job-Manager/wiki)
