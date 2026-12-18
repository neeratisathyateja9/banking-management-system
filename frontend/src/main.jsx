import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";
const API = "http://127.0.0.1:8000";

function App() {
  const [accounts,setAccounts] = useState([]);
  const [name,setName] = useState("");
  const [email,setEmail] = useState("");
  const [amounts,setAmounts] = useState({});
  const [message,setMessage] = useState("");
  async function load() {
    try { const r=await fetch(`${API}/api/accounts`); setAccounts(await r.json()); }
    catch { setMessage("Start the backend to load accounts."); }
  }
  useEffect(()=>{load();},[]);
  async function createAccount(e) {
    e.preventDefault(); setMessage("");
    const r=await fetch(`${API}/api/accounts`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({customer_name:name,email})});
    const data=await r.json();
    if(!r.ok){setMessage(data.detail || "Could not create account");return;}
    setName("");setEmail("");setMessage("Demo account created.");load();
  }
  async function transact(id,kind) {
    const amount=Number(amounts[id]);
    if(!amount || amount<=0){setMessage("Enter an amount greater than zero.");return;}
    const r=await fetch(`${API}/api/accounts/${id}/${kind}`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({amount})});
    const data=await r.json();setMessage(r.ok?`${kind} successful. New balance: ₹${data.balance}`:(data.detail || "Transaction failed"));load();
  }
  return <main><header><p className="eyebrow">Learning project • Demo only</p><h1>Banking Management</h1><p>Create sample accounts and practise basic transaction workflows.</p></header>
    <section className="panel"><h2>Open a demo account</h2><form onSubmit={createAccount}>
      <input placeholder="Customer name" value={name} onChange={e=>setName(e.target.value)} required minLength="2"/>
      <input type="email" placeholder="Email address" value={email} onChange={e=>setEmail(e.target.value)} required/>
      <button>Create account</button></form>{message&&<p className="message">{message}</p>}</section>
    <section><h2>Accounts</h2><div className="cards">{accounts.map(a=><article className="card" key={a.id}>
      <span className="tag">Account #{a.id}</span><h3>{a.customer_name}</h3><p className="muted">{a.email}</p><strong>Balance: ₹{Number(a.balance).toFixed(2)}</strong>
      <input type="number" min="0.01" step="0.01" placeholder="Amount" value={amounts[a.id]||""} onChange={e=>setAmounts({...amounts,[a.id]:e.target.value})}/>
      <div className="actions"><button onClick={()=>transact(a.id,"deposit")}>Deposit</button><button className="secondary" onClick={()=>transact(a.id,"withdraw")}>Withdraw</button></div>
      <button className="textButton" onClick={async()=>{const r=await fetch(`${API}/api/accounts/${a.id}/transactions`);const t=await r.json();setMessage(JSON.stringify(t));}}>View transaction history</button>
    </article>)}</div>{accounts.length===0&&<p className="muted">No accounts yet.</p>}</section>
    <footer>Educational simulation only. Not connected to a bank; do not use real customer or financial data.</footer></main>;
}
createRoot(document.getElementById("root")).render(<App/>);
