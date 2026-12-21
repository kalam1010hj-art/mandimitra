import { useEffect, useMemo, useState } from "react";
import { ArrowDownRight, ArrowUpRight, BarChart3, CalendarDays, ChevronLeft, ChevronRight, CircleAlert, MapPin, Search, Sprout, TrendingUp } from "lucide-react";
import { getMarketPrices } from "./api/marketApi";
import styles from "./styles/Signature.module.css";
import "./styles/app.css";

const initialFilters = { state: "Telangana", district: "", market: "", commodity: "", variety: "", grade: "" };
const formatPrice = (value) => {
  const number = Number(value);
  return Number.isFinite(number) ? new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 }).format(number) : "—";
};

export default function App() {
  const [filters, setFilters] = useState(initialFilters);
  const [draft, setDraft] = useState(initialFilters);
  const [page, setPage] = useState(0);
  const [result, setResult] = useState({ records: [], total: 0, source: "data.gov.in · AGMARKNET" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    setLoading(true);
    setError("");
    getMarketPrices({ ...filters, limit: 30, offset: page * 30 })
      .then((data) => setResult(data))
      .catch((requestError) => {
        setResult({ records: [], total: 0, source: "data.gov.in · AGMARKNET" });
        setError(requestError.response?.data?.error || "Could not load market prices. Check your connection and try again.");
      })
      .finally(() => setLoading(false));
  }, [filters, page]);

  const records = result.records || [];
  const pageCount = Math.max(1, Math.ceil((result.total || 0) / 30));
  const summary = useMemo(() => {
    const values = records.map((row) => Number(row.modal_price)).filter(Number.isFinite);
    return {
      average: values.length ? values.reduce((sum, value) => sum + value, 0) / values.length : null,
      highest: values.length ? Math.max(...values) : null,
      lowest: values.length ? Math.min(...values) : null,
    };
  }, [records]);

  const updateDraft = (event) => setDraft({ ...draft, [event.target.name]: event.target.value });
  const applyFilters = (event) => {
    event.preventDefault();
    setPage(0);
    setFilters({ ...draft });
  };
  const clearFilters = () => {
    const cleared = { ...initialFilters, state: "" };
    setDraft(cleared);
    setFilters(cleared);
    setPage(0);
  };

  return (
    <main className={styles.shell}>
      <header className={styles.navFrame}>
        <nav className={styles.nav} aria-label="Main navigation">
          <a className={styles.brand} href="/" aria-label="MandiMitra home">
            <span className={styles.brandMark}><Sprout size={21} /></span>
            <span><span className={styles.brandName}>mandimitra</span><span className={styles.brandDescriptor}>THE INDIAN MARKET NOTEBOOK</span></span>
          </a>
          <div className={styles.navLinks}><a className={styles.navLink} href="#markets">Market prices</a><a className={styles.navLink} href="#about">Our data</a></div>
          <a className={styles.navAction} href="#markets"><MapPin size={15} /> Explore mandis</a>
        </nav>
      </header>

      <section className={styles.hero}>
        <div className={styles.heroCopy}>
          <p className={styles.heroKicker}>A clearer view of the mandi</p>
          <h1 className={styles.heroTitle}>Know your market.<br /><em>Know your worth.</em></h1>
          <p className={styles.heroDescription}>Daily wholesale crop prices from agricultural markets across India, gathered from government-reported mandi data.</p>
          <div className={styles.heroActions}><a className={styles.buttonPrimary} href="#markets">Explore market prices <TrendingUp size={17} /></a><a className={styles.buttonSecondary} href="#about">Understand the data</a></div>
        </div>
        <aside className={styles.heroAside}><div className={styles.marketTicket}>
          <span className={styles.ticketLabel}>THE MARKET SNAPSHOT</span><span className={styles.ticketPrice}>{result.total ? formatPrice(result.total) : "—"}</span><span className={styles.ticketMeta}>matching records in this search</span>
          <span className="ticketRule" /><span className={styles.ticketLabel}>SOURCE</span><strong>AGMARKNET / OGD India</strong><span className={styles.ticketMeta}>Government-reported market arrivals and prices</span>
        </div></aside>
      </section>

      <section className="marketSection" id="markets">
        <div className="sectionHeading"><div><p className="eyebrow">THE PRICE BOARD</p><h2>Find your crop's market value</h2><p className="sectionIntro">Filter by place or crop to see reported mandi prices. Prices are shown per quintal.</p></div><span className="liveBadge"><span /> Government data feed</span></div>
        <form className="filterPanel" onSubmit={applyFilters}>
          <label>State<input name="state" value={draft.state} onChange={updateDraft} placeholder="e.g. Telangana" /></label>
          <label>District<input name="district" value={draft.district} onChange={updateDraft} placeholder="Any district" /></label>
          <label>Market<input name="market" value={draft.market} onChange={updateDraft} placeholder="Mandi name" /></label>
          <label>Crop / commodity<input name="commodity" value={draft.commodity} onChange={updateDraft} placeholder="e.g. Paddy" /></label>
          <label>Variety<input name="variety" value={draft.variety} onChange={updateDraft} placeholder="Any variety" /></label>
          <div className="filterActions"><button className="searchButton" type="submit"><Search size={16} /> Search prices</button><button className="clearButton" type="button" onClick={clearFilters}>Clear</button></div>
        </form>
        <div className="metricStrip">
          <Metric icon={<BarChart3 />} label="Average modal price" value={summary.average === null ? "—" : `₹${formatPrice(summary.average)}`} />
          <Metric icon={<ArrowUpRight />} label="Highest on this page" value={summary.highest === null ? "—" : `₹${formatPrice(summary.highest)}`} />
          <Metric icon={<ArrowDownRight />} label="Lowest on this page" value={summary.lowest === null ? "—" : `₹${formatPrice(summary.lowest)}`} />
          <Metric icon={<CalendarDays />} label="Matching records" value={formatPrice(result.total)} />
        </div>
        <div className="tableTopline"><div><h3>Market arrivals & prices</h3><p>All prices are ₹ per quintal · Latest records returned by the source</p></div><span className="recordCount">{result.total ? `${formatPrice(result.total)} records` : "No records yet"}</span></div>
        {error && <div className="errorPanel" role="alert"><CircleAlert size={19} /><div><strong>Market data unavailable</strong><p>{error}</p></div></div>}
        <div className="tableWrap"><table>
          <thead><tr><th>Crop & variety</th><th>Market</th><th>District / state</th><th>Arrival date</th><th>Min price</th><th>Max price</th><th className="modalColumn">Modal price</th></tr></thead>
          <tbody>
            {loading && <tr><td colSpan="7" className="tableMessage">Fetching government market records…</td></tr>}
            {!loading && !error && records.length === 0 && <tr><td colSpan="7" className="tableMessage">No market records match these filters. Try a different crop or location.</td></tr>}
            {!loading && records.map((row, index) => <tr key={`${row.state}-${row.market}-${row.commodity}-${row.arrival_date}-${index}`}>
              <td><strong>{row.commodity || "—"}</strong><small>{[row.variety, row.grade].filter(Boolean).join(" · ")}</small></td><td>{row.market || "—"}</td><td>{row.district || "—"}<small>{row.state || "—"}</small></td><td>{row.arrival_date || "—"}</td><td>₹{formatPrice(row.min_price)}</td><td>₹{formatPrice(row.max_price)}</td><td className="modalColumn"><strong>₹{formatPrice(row.modal_price)}</strong></td>
            </tr>)}
          </tbody>
        </table></div>
        <div className="pagination"><span>Page {page + 1} of {pageCount}</span><div><button disabled={page === 0 || loading} onClick={() => setPage(page - 1)} aria-label="Previous page"><ChevronLeft size={17} /></button><button disabled={page + 1 >= pageCount || loading} onClick={() => setPage(page + 1)} aria-label="Next page"><ChevronRight size={17} /></button></div></div>
      </section>

      <section className="dataNote" id="about"><div className="dataNoteIcon"><Sprout size={22} /></div><div><p className="eyebrow">TRANSPARENCY FIRST</p><h2>Prices with a source, not guesses.</h2><p>MandiMitra reads the Government of India's Open Government Data resource for daily mandi prices. Market rates can vary by quality, variety, arrivals and local trading conditions. Always confirm the latest rate with the mandi before making a sale.</p><small>Dataset: Current Daily Price of Various Commodities from Various Markets (Mandi) · Resource ID: 9ef84268-d588-465a-a308-a864a43d0070</small></div></section>
      <footer className="siteFooter"><span>© {new Date().getFullYear()} MandiMitra</span><span>Built for better-informed farming decisions.</span><a href="https://data.gov.in/" target="_blank" rel="noreferrer">Open Government Data Platform ↗</a></footer>
    </main>
  );
}

function Metric({ icon, label, value }) {
  return <div className="metricItem"><span className="metricIcon">{icon}</span><span className="metricText"><small>{label}</small><strong>{value}</strong></span></div>;
}
