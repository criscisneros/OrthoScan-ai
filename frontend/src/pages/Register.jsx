import React, { useState } from "react";
import client from "../api/client";
import { useNavigate } from "react-router-dom";

export default function Register() {
  const [form, setForm] = useState({ username: "", email: "", password: "", role: "patient" });
  const [msg, setMsg] = useState("");
  const nav = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    try {
      await client.post("/auth/register", form);
      setMsg("Account created — please log in.");
      setTimeout(() => nav("/login"), 1000);
    } catch (err) {
      setMsg(err.response?.data?.detail || "Error");
    }
  };

  return (
    <form onSubmit={submit}>
      <h3>Register</h3>
      <input placeholder="Username" required onChange={e => setForm({ ...form, username: e.target.value })} /><br/>
      <input placeholder="Email" required onChange={e => setForm({ ...form, email: e.target.value })} /><br/>
      <input placeholder="Password" type="password" required onChange={e => setForm({ ...form, password: e.target.value })} /><br/>
      <select onChange={e => setForm({ ...form, role: e.target.value })} value={form.role}>
        <option value="patient">Patient</option>
        <option value="clinician">Clinician</option>
      </select><br/>
      <button type="submit">Create account</button>
      <p>{msg}</p>
    </form>
  );
}
