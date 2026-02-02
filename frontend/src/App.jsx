import React, { useState } from 'react'
import axios from 'axios'

const API = (path) => `${import.meta.env.VITE_API_BASE || 'http://localhost:8000'}${path}`

export default function App(){
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [token, setToken] = useState(localStorage.getItem('token')||'')
  const [pending, setPending] = useState([])
  const [showRegister, setShowRegister] = useState(false)
  const [regEmail, setRegEmail] = useState('')
  const [regPassword, setRegPassword] = useState('')
  const [regFullName, setRegFullName] = useState('')
  const [regAge, setRegAge] = useState('')
  const [message, setMessage] = useState('')

  async function login(e){
    e.preventDefault()
    const form = new URLSearchParams();
    form.append('username', email)
    form.append('password', password)
    const res = await axios.post(API('/token'), form)
    setToken(res.data.access_token)
    localStorage.setItem('token', res.data.access_token)
    fetchPending(res.data.access_token)
  }

  async function registerUser(e){
    e.preventDefault()
    try{
      const payload = { email: regEmail, password: regPassword, full_name: regFullName }
      if(regAge) payload.age = Number(regAge)
      const res = await axios.post(API('/register'), payload)
      setMessage('Registered successfully — status: ' + res.data.status)
      setShowRegister(false)
      setRegEmail('')
      setRegPassword('')
      setRegFullName('')
      setRegAge('')
    }catch(err){
      setMessage(err?.response?.data?.detail || 'Registration failed')
    }
  }

  async function fetchPending(t){
    const res = await axios.get(API('/admin/pending'), { headers: { Authorization: `Bearer ${t}` }})
    setPending(res.data)
  }

  async function act(id, action){
    await axios.post(API(`/admin/${action}/${id}`), {}, { headers: { Authorization: `Bearer ${token}` }})
    fetchPending(token)
  }

  return (
    <div style={{padding:20}}>
      {message && <div style={{marginBottom:10}}>{message}</div>}
      {!token ? (
        showRegister ? (
          <form onSubmit={registerUser}>
            <h2>Register</h2>
            <div><input placeholder="email" value={regEmail} onChange={e=>setRegEmail(e.target.value)} /></div>
            <div><input placeholder="full name" value={regFullName} onChange={e=>setRegFullName(e.target.value)} /></div>
            <div><input placeholder="age" value={regAge} onChange={e=>setRegAge(e.target.value)} /></div>
            <div><input placeholder="password" type="password" value={regPassword} onChange={e=>setRegPassword(e.target.value)} /></div>
            <button>Register</button>
            <button type="button" onClick={()=>{setShowRegister(false); setMessage('')}} style={{marginLeft:8}}>Back to Login</button>
          </form>
        ) : (
          <form onSubmit={login}>
            <h2>Admin Login</h2>
            <div><input placeholder="email" value={email} onChange={e=>setEmail(e.target.value)} /></div>
            <div><input placeholder="password" type="password" value={password} onChange={e=>setPassword(e.target.value)} /></div>
            <button>Login</button>
            <button type="button" onClick={()=>{setShowRegister(true); setMessage('')}} style={{marginLeft:8}}>Register as user</button>
          </form>
        )
      ) : (
        <div>
          <h2>Pending Users</h2>
          <button onClick={()=>{localStorage.removeItem('token'); setToken(''); setMessage('')}}>Logout</button>
          <ul>
            {pending.map(u=> (
              <li key={u.id}>{u.email} ({u.full_name}) - {u.status} <button onClick={()=>act(u.id,'approve')}>Approve</button> <button onClick={()=>act(u.id,'reject')}>Reject</button></li>
            ))}
          </ul>
          <button onClick={()=>fetchPending(token)}>Refresh</button>
        </div>
      )}
    </div>
  )
}
