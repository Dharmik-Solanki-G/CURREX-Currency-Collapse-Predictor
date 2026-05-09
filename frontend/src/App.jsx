import TopBar from "./components/TopBar";
import TopRiskPanel from "./components/TopRiskPanel";
import StatsStrip from "./components/StatsStrip";
import TerminalMatrix from "./components/TerminalMatrix";
import BacktestChart from "./components/BacktestChart";
import CurrencyModal from "./components/CurrencyModal";
import useRiskData from "./hooks/useRiskData";
import "./styles/bloomberg.css";

export default function App() {
  const { currencies, topRisk, selectedCurrency, setSelectedCurrency, loading, error, lastUpdated, refresh, refreshLive, liveRefreshing } = useRiskData();
  const selected = currencies.find((c) => c.currency_code === selectedCurrency) || null;
  if (loading) return <div className="boot-screen">INITIALIZING CURREX SIGNAL ENGINE...</div>;
  if (error) return <div className="error-banner">{error}</div>;
  return (
    <div className="app-shell terminal-app">
      <TopBar
        topRisk={topRisk}
        currenciesCount={currencies.length}
        lastUpdated={lastUpdated}
        onRefresh={refresh}
        onLiveRefresh={refreshLive}
        liveRefreshing={liveRefreshing}
      />
      <div className="terminal-layout">
        <aside className="terminal-sidebar">
          <TopRiskPanel topRisk={topRisk} onSelect={setSelectedCurrency} />
        </aside>
        <main className="terminal-main">
          <StatsStrip currencies={currencies} lastUpdated={lastUpdated} />
          <TerminalMatrix currencies={currencies} onSelectRow={setSelectedCurrency} />
          <section className="terminal-backtest">
            <div className="panel-bar amber">■ BACKTEST / HISTORICAL</div>
            <BacktestChart defaultCode={selectedCurrency || "RUB"} currencyCodes={currencies.map((c) => c.currency_code)} />
          </section>
        </main>
      </div>
      {selectedCurrency && <CurrencyModal currency={selected} onClose={() => setSelectedCurrency(null)} />}
    </div>
  );
}
