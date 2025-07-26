'use client'
import { useEffect, useState } from 'react'
import axios from 'axios'
import { Card } from '@/components/ui/card'

const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL

type Job = {
  id: string | number
  name: string
  status: string
  created_at: string
}

export default function DashboardPage() {
  const [jobs, setJobs] = useState<Job[]>([])

  useEffect(() => {
    axios.get(`${backendUrl}/get_jobs`).then(res => setJobs(res.data as Job[]))
  }, [])

  /*return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 p-4">
      {jobs.map((job: any) => (
        <Card key={job.id} className="p-4">
          <h3 className="text-lg font-bold">{job.name}</h3>
          <p>Status: {job.status}</p>
          <p>Submitted: {job.created_at}</p>
        </Card>
      ))}
    </div>
  )*/
 return
}
