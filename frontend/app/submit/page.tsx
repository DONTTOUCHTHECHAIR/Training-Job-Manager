'use client'
import { useState } from 'react'
import axios from 'axios'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Button } from '@/components/ui/button'

const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL

export default function SubmitPage() {
  const [jobName, setJobName] = useState('')
  const [params, setParams] = useState('')

  const handleSubmit = async () => {
    await axios.post(`${backendUrl}/submit-job`, {
      name: jobName,
      hyperparams: params
    })
    alert('Job submitted!')
  }

  return (
    <div className="max-w-xl mx-auto mt-10 space-y-4">
      <Input placeholder="Job name" value={jobName} onChange={(e) => setJobName(e.target.value)} />
      <Textarea placeholder="Hyperparams (JSON)" value={params} onChange={(e) => setParams(e.target.value)} />
      <Button onClick={handleSubmit}>Submit</Button>
    </div>
  )
}
