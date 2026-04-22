import { useMemo, useState } from "react";

import { AppliedFilters } from "./components/AppliedFilters";
import { FilterRenderer } from "./components/FilterRenderer";
import { ResultsList } from "./components/ResultsList";
import { useFilters } from "./hooks/useFilters";

export default function App() {
  const [autoApply, setAutoApply] = useState(false);
  const {
    schema,
    values,
    products,
    appliedQuery,
    loadingSchema,
    loadingProducts,
    error,
    setFilterValue,
    applyFilters,
    resetFilters,
  } = useFilters(autoApply);

  const metadataPreview = useMemo(() => {
    if (!schema) {
      return "";
    }
    return JSON.stringify(schema.filters.slice(0, 2), null, 2);
  }, [schema]);

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <h1>TableFilters Demo</h1>
          <p>Products API</p>
        </div>
        <label className="auto-apply">
          <input type="checkbox" checked={autoApply} onChange={(event) => setAutoApply(event.target.checked)} />
          Auto apply
        </label>
      </header>

      {error ? <div className="error-banner">{error}</div> : null}

      <section className="workspace">
        <aside className="filters-panel">
          <div className="panel-heading">
            <h2>Filters</h2>
            {loadingSchema ? <span>Loading schema...</span> : <span>{schema?.filters.length || 0} fields</span>}
          </div>

          {schema ? (
            <>
              <FilterRenderer
                filters={schema.filters}
                values={values}
                disabled={loadingProducts}
                onChange={setFilterValue}
              />
              <div className="actions-row">
                <button type="button" className="primary-button" disabled={loadingProducts} onClick={applyFilters}>
                  Apply filters
                </button>
                <button type="button" className="secondary-button" disabled={loadingProducts} onClick={resetFilters}>
                  Reset
                </button>
              </div>
            </>
          ) : (
            <div className="empty-state">Filter metadata is not loaded.</div>
          )}
        </aside>

        <section className="results-panel">
          <div className="panel-heading">
            <h2>Results</h2>
            <span>{loadingProducts ? "Loading" : `${products.length} rows`}</span>
          </div>

          {schema ? <AppliedFilters filters={schema.filters} values={values} queryString={appliedQuery} /> : null}
          <ResultsList products={products} loading={loadingProducts || loadingSchema} />

          {metadataPreview ? (
            <details className="metadata-preview">
              <summary>Metadata sample</summary>
              <pre>{metadataPreview}</pre>
            </details>
          ) : null}
        </section>
      </section>
    </main>
  );
}
