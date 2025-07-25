# PathOn-Training-Job-Manager

# Project Overview
Design and implement a full-stack application for managing robotics policy network training jobs. The system should handle job submission, queueing, execution, and status tracking. For training jobs, we simplify the model training infrastructure by using Modal serverless model training.

Reference: PathOn AI Awesome LeRobot Repository (https://github.com/PathOn-AI/awesome-lerobot/tree/main/modal_training)

# Deadline
Due: July 29, 11:59 PM PST
This project is NOT timed - work at your own pace and submit when ready. You are free to use any AI coding tools like Cursor, Claude Code, Codex, Gemini CLI.

# Core Requirements
Build a training job management system with:

Frontend: Job creation form + dashboard showing job status
Backend: API for job submission + SQS queue management + Modal integration
Job Flow: Pending → Training → Completed/Failed
Important: If you are unfamiliar with this tech stack and don't know how to get started, we are not a good fit. This represents the day-to-day work of our production system. Please just let us know and simply don't work on this project.

# Technical Requirements
Required Tech Stack
Frontend: Next.js (Page Router), shadcn/ui, Tailwind CSS
Backend: FastAPI server deployed on AWS ECS
Training Service: Modal (serverless)
Database: Supabase
Queue: AWS SQS
Authentication: Clerk (optional but recommended)
Deliverables
Complete source code with clear documentation
Brief explanation of your architecture decisions
Demo video or screenshots showing the working application
Evaluation Criteria
No need for a fancy frontend - the key evaluation focuses on the design and implementation of backend and infrastructure components, particularly AWS ECS service and SQS queue design.

Good luck! We're looking forward to seeing your implementation.
