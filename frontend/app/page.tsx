'use client'
import { useEffect, useState } from 'react'
import axios from 'axios'
import { Card } from '@/components/ui/card'
import Link from 'next/link'


const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL

type Job = {
  id: string | number
  name: string
  status: string
  created_at: string
  progress: number
  details: string | null
}

export default function DashboardPage() {
  const [jobs, setJobs] = useState<Job[]>([])

  useEffect(() => {
    axios.get(`${backendUrl}/jobs`).then(res => setJobs(res.data as Job[]))
  }, [])

  const handleDelete = async (jobId: string | number) => {
    try {
      await axios.post(`${backendUrl}/delete-job/`, { job_id: jobId })
      setJobs(jobs => jobs.filter(job => job.id !== jobId))
    } catch (error) {
      console.error('Failed to delete job', error)
    }
  }

  return (
    <div className="p-4">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Current Jobs</h1>
        <Link
          href="/submit"
          className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
        >
          Submit Job
        </Link>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {jobs.map((job: Job) => (
          <Card key={job.id} className="p-4">
            <h3 className="text-lg font-bold">{job.name}</h3>
            <p>Status: {job.status}</p>
            <p>Progress: {job.progress} </p>
            <p>Submitted: {job.created_at}</p>
            <p> Details: {job.details}</p>
            <button
              className="mt-2 px-3 py-1 bg-red-500 text-white rounded hover:bg-red-600"
              onClick={() => handleDelete(job.id)}
            >
              Delete
            </button>
          </Card>
        ))}
      </div>
    </div>
  )
}