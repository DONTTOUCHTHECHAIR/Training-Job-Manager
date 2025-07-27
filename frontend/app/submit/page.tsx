'use client'
import { useState, useEffect } from 'react'
import axios from 'axios'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import {
  Select,
  SelectTrigger,
  SelectContent,
  SelectItem,
  SelectValue,
} from '@/components/ui/select'

const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL

type Job = {
  function: string
  label: string
  params: Record<string, string | number>
}

export default function SubmitPage() {
  const [jobs, setJobs] = useState<Job[]>([])
  const [selectedJob, setSelectedJob] = useState<Job | null>(null)
  const [paramValues, setParamValues] = useState<Record<string, string>>({})

  useEffect(() => {
    fetch('/jobs.json')
      .then((res) => res.json())
      .then((data: Job[]) => setJobs(data))
  }, [])

  const handleJobChange = (value: string) => {
    const job = jobs.find((j) => j.function === value) ?? null
    setSelectedJob(job)

    if (job) {
      // Convert all params to string for inputs
      const initialParams: Record<string, string> = {}
      Object.entries(job.params).forEach(([k, v]) => {
        initialParams[k] = String(v)
      })
      setParamValues(initialParams)
    } else {
      setParamValues({})
    }
  }

  const handleParamChange = (key: string, value: string) => {
    setParamValues((prev) => ({ ...prev, [key]: value }))
  }

  const handleSubmit = async () => {
    if (!selectedJob) return
    try {
      await axios.post(`${backendUrl}/submit-job`, {
        function: selectedJob.function,
        params: paramValues,
      })
      alert('Job submitted!')
    } catch (err) {
      alert('Submission failed')
    }
  }

  return (
    <div className="max-w-xl mx-auto mt-10 space-y-4">
      <Select onValueChange={handleJobChange}>
        <SelectTrigger>
          <SelectValue placeholder="Select job function" />
        </SelectTrigger>
        <SelectContent>
          {jobs.map((job) => (
            <SelectItem key={job.function} value={job.function}>
              {job.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      {selectedJob &&
        Object.entries(selectedJob.params).map(([key]) => (
          <Input
            key={key}
            placeholder={key}
            value={paramValues[key] ?? ''}
            onChange={(e) => handleParamChange(key, e.target.value)}
          />
        ))}

      <Button onClick={handleSubmit} disabled={!selectedJob}>
        Submit
      </Button>
    </div>
  )
}
