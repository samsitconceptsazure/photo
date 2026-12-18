export const dynamic = "force-dynamic";
type Order = { id: string; product: string; date: string; total: string };
type Dashboard = { data_mode: string; currency: string; order_count: number; paid_revenue: string; orders: Order[] };
type Release = { version: string; git_commit: string; build_number: string };
import { headers } from "next/headers";
import { appProfile, readInternal as read } from "../lib/runtime.mjs";
export default async function Home() {
  const secure = appProfile() === "aws-secure";
  const token = secure ? (await headers()).get("x-amzn-oidc-data") : null;
  const [data, release] = await Promise.all([read<Dashboard>("/dashboard", token), read<Release>("/version")]);
  const money = (value: string) => new Intl.NumberFormat("en-US", {style:"currency",currency:"USD"}).format(Number(value));
  return <main className="shell">
    <aside><div className="brand"><div className="brandmark">S</div><div>Studio Analytics<small>SamsITConcepts</small></div></div>
      <nav><span className="active">Overview</span></nav><p className="side-note">{secure ? "Module 07 · Secure DEV" : "Module 01 · Local training pilot"}</p></aside>
    <section className="content"><header><div><p className="eyebrow">STUDIO OPERATIONS</p><h1>Business overview</h1><p className="sub">Synthetic studio sales · read-only demonstration</p></div><div className={data ? "status" : "status bad"}>{data?"API connected":secure?"Access restricted":"API unavailable"}</div></header>
      {!data ? <div className="error">{secure ? "Authentication or authorization required. Contact the sandbox administrator." : "Cannot reach the internal API. Start the FastAPI service, confirm INTERNAL_API_URL and refresh."}</div> :
      <><div className="cards"><article><p>Paid revenue</p><strong>{money(data.paid_revenue)}</strong></article><article><p>Orders</p><strong>{data.order_count}</strong></article><article><p>Average order</p><strong>{money(data.order_count ? String(Number(data.paid_revenue)/data.order_count) : "0")}</strong></article></div>
      <div className="panel"><h2>Sales by order</h2><div className="bars">{data.orders.map(o=><div className="barrow" key={o.id}><span>{o.product}</span><div className="track"><div className="bar" style={{width:100*Number(o.total)/Math.max(1,...data.orders.map(r=>Number(r.total)))+"%"}}/></div><b>{money(o.total)}</b></div>)}</div></div>
      <div className="panel"><h2>Recent orders</h2><div className="table-wrap"><table><thead><tr><th>Order</th><th>Product</th><th>Date</th><th>Amount</th></tr></thead><tbody>{data.orders.map(o=><tr key={o.id}><td>{o.id}</td><td>{o.product}</td><td>{o.date}</td><td>{money(o.total)}</td></tr>)}</tbody></table></div></div></>}
      <footer>Release {release?.version || "unavailable"} · build {release?.build_number || "unknown"} · synthetic data only. {secure ? "Secure DEV profile · authorized users only." : "Local demo · cloud integrations disabled."}</footer>
    </section></main>;
}
