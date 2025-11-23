import React, { useState } from "react";
import client from "../api/client";
import { useNavigate } from "react-router-dom";

export default function Login() {
  const [form, setForm] = useState({ email: "", password: "" });
  const [msg, setMsg] = useState("");
  const nav = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    try {
      const res = await client.post("/auth/login", form);
      localStorage.setItem("token", res.data.access_token);
      localStorage.setItem("role", res.data.role || "patient");
      setMsg("Logged in!");
      nav("/dashboard");
    } catch (err) {
      setMsg("Login failed");
    }
  };

  return (
    <form onSubmit={submit}>
      <h3>Login</h3>
      <input placeholder="Email" onChange={e => setForm({ ...form, email: e.target.value })} /><br/>
      <input placeholder="Password" type="password" onChange={e => setForm({ ...form, password: e.target.value })} /><br/>
      <button type="submit">Login</button>
      <p>{msg}</p>
    </form>
  );
}
