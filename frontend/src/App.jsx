import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity,
  ArrowDownLeft,
  ArrowLeftRight,
  ArrowUpRight,
  Boxes,
  Check,
  CircleAlert,
  Clock3,
  LayoutDashboard,
  LoaderCircle,
  Package,
  Plus,
  RefreshCw,
  Search,
  ShieldCheck,
  Truck,
  Warehouse,
  X,
} from "lucide-react";

const API = "/api/v1";
const PAGE_SIZE = 500;
const NAV_ITEMS = [
  { id: "overview", label: "Overview", Icon: LayoutDashboard },
  { id: "inventory", label: "Inventory", Icon: Boxes },
  { id: "catalog", label: "Catalog", Icon: Package },
  { id: "operations", label: "Operations", Icon: Activity },
];
const MOVEMENT_TYPES = {
  receipt: { label: "Received", className: "positive", Icon: ArrowDownLeft },
  dispatch: { label: "Dispatched", className: "negative", Icon: ArrowUpRight },
  transfer: { label: "Transfer", className: "neutral", Icon: ArrowLeftRight },
  adjustment: { label: "Adjustment", className: "neutral", Icon: Activity },
};

async function request(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers,
    },
  });
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      message = body.detail || message;
    } catch {
      // Retain the HTTP error when the response isn't JSON.
    }
    throw new Error(message);
  }
  return response.status === 204 ? null : response.json();
}

const quantity = (value) =>
  new Intl.NumberFormat("en-US", { maximumFractionDigits: 3 }).format(
    Number(value || 0),
  );
const money = (value) =>
  value == null
    ? "—"
    : new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: "USD",
        maximumFractionDigits: 2,
      }).format(Number(value));
const dateTime = (value) =>
  value
    ? new Intl.DateTimeFormat("en", {
        month: "short",
        day: "numeric",
        hour: "numeric",
        minute: "2-digit",
      }).format(new Date(value))
    : "—";

function App() {
  const [activePage, setActivePage] = useState("overview");
  const [data, setData] = useState({
    health: null,
    products: [],
    categories: [],
    warehouses: [],
    suppliers: [],
    inventory: [],
    movements: [],
  });
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [loadError, setLoadError] = useState("");
  const [notice, setNotice] = useState("");
  const [modal, setModal] = useState("");
  const [search, setSearch] = useState("");

  const loadData = useCallback(async (background = false) => {
    setLoadError("");
    background ? setRefreshing(true) : setLoading(true);
    const requests = {
      health: request("/health"),
      products: request(`/products?limit=${PAGE_SIZE}`),
      categories: request(`/categories?limit=${PAGE_SIZE}`),
      warehouses: request(`/warehouses?limit=${PAGE_SIZE}`),
      suppliers: request(`/suppliers?limit=${PAGE_SIZE}`),
      inventory: request(`/inventory?limit=${PAGE_SIZE}`),
      movements: request("/stock-movements?limit=30"),
    };
    const entries = Object.entries(requests);
    const results = await Promise.allSettled(entries.map(([, promise]) => promise));
    const next = Object.fromEntries(
      entries.map(([key], index) => [key, results[index]]),
    );
    setData((current) => {
      const updated = { ...current };
      for (const [key, result] of Object.entries(next)) {
        if (result.status === "fulfilled") updated[key] = result.value;
      }
      return updated;
    });
    const requiredFailure = ["products", "inventory", "movements"].find(
      (key) => next[key].status === "rejected",
    );
    if (requiredFailure) {
      setLoadError(next[requiredFailure].reason?.message || "Could not load data.");
    } else {
      const optionalFailures = Object.keys(next).filter(
        (key) => next[key].status === "rejected",
      );
      if (optionalFailures.length) {
        setLoadError(`Some data did not load: ${optionalFailures.join(", ")}.`);
      }
    }
    setLoading(false);
    setRefreshing(false);
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  useEffect(() => {
    if (!notice) return undefined;
    const timer = window.setTimeout(() => setNotice(""), 4000);
    return () => window.clearTimeout(timer);
  }, [notice]);

  const productById = useMemo(
    () => new Map(data.products.map((item) => [item.id, item])),
    [data.products],
  );
  const warehouseById = useMemo(
    () => new Map(data.warehouses.map((item) => [item.id, item])),
    [data.warehouses],
  );
  const categoryById = useMemo(
    () => new Map(data.categories.map((item) => [item.id, item])),
    [data.categories],
  );
  const lowStock = data.inventory.filter(
    (item) => Number(item.on_hand_quantity) <= Number(item.reorder_point),
  );
  const totalUnits = data.inventory.reduce(
    (sum, item) => sum + Number(item.on_hand_quantity),
    0,
  );

  async function submitForm(kind, formData) {
    const body = Object.fromEntries(formData.entries());
    const endpoint = {
      product: "/products",
      category: "/categories",
      warehouse: "/warehouses",
      supplier: "/suppliers",
      movement: "/stock-movements",
    }[kind];

    if (kind === "product") {
      body.category_id = body.category_id ? Number(body.category_id) : null;
      body.unit_cost = body.unit_cost ? Number(body.unit_cost) : null;
      body.selling_price = body.selling_price ? Number(body.selling_price) : null;
      body.description ||= null;
      body.is_active = true;
    }
    if (kind === "category") body.description ||= null;
    if (kind === "warehouse") {
      body.location ||= null;
      body.is_active = true;
    }
    if (kind === "supplier") {
      body.code ||= null;
      body.email ||= null;
      body.phone ||= null;
      body.contact_name ||= null;
      body.reliability_score = body.reliability_score
        ? Number(body.reliability_score)
        : null;
      body.is_active = true;
    }
    if (kind === "movement") {
      body.product_id = Number(body.product_id);
      body.quantity = Number(body.quantity);
      body.source_warehouse_id = body.source_warehouse_id
        ? Number(body.source_warehouse_id)
        : null;
      body.destination_warehouse_id = body.destination_warehouse_id
        ? Number(body.destination_warehouse_id)
        : null;
      body.reason ||= null;
      body.actor_reference ||= "inventory-manager";
      body.idempotency_key = crypto.randomUUID();
    }

    await request(endpoint, { method: "POST", body: JSON.stringify(body) });
    setModal("");
    setNotice(
      kind === "movement"
        ? "Movement saved — inventory balance updated."
        : `${kind[0].toUpperCase()}${kind.slice(1)} created.`,
    );
    await loadData(true);
  }

  const filteredProducts = data.products.filter((product) => {
    const term = search.trim().toLowerCase();
    return (
      !term ||
      product.name.toLowerCase().includes(term) ||
      product.sku.toLowerCase().includes(term)
    );
  });
  const title = NAV_ITEMS.find((item) => item.id === activePage)?.label;
  const databaseConnected = data.health?.database === "connected";

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <button className="brand" aria-label="MAIMS home" onClick={() => setActivePage("overview")}>
          <span className="brand-mark"><Boxes size={20} /></span>
          <span>maims<span className="brand-period">.</span></span>
        </button>
        <div className="side-caption">WORKSPACE</div>
        <div className="workspace-card">
          <span className="workspace-avatar">N</span>
          <span><strong>Northstar Supply</strong><small>Inventory workspace</small></span>
          <span className="workspace-menu">···</span>
        </div>
        <div className="side-caption nav-caption">OPERATIONS</div>
        <nav className="side-nav" aria-label="Main navigation">
          {NAV_ITEMS.map(({ id, label, Icon }) => (
            <button
              className={`nav-link ${activePage === id ? "active" : ""}`}
              key={id}
              aria-label={label}
              onClick={() => setActivePage(id)}
            >
              <Icon size={18} />
              <span>{label}</span>
              {id === "inventory" && lowStock.length > 0 && (
                <span className="nav-count">{lowStock.length}</span>
              )}
            </button>
          ))}
        </nav>
        <div className="sidebar-spacer" />
        <div
          className="connection-card"
          aria-label={databaseConnected ? "Database connected" : "Database offline"}
          title={databaseConnected ? "Database connected" : "Database offline"}
        >
          <span className={`connection-dot ${databaseConnected ? "connected" : ""}`} />
          <span><strong>{databaseConnected ? "Database connected" : "Database offline"}</strong><small>PostgreSQL · live</small></span>
        </div>
        <a className="docs-link" href="/docs" target="_blank" rel="noreferrer">
          <ShieldCheck size={16} /> API documentation <ArrowUpRight size={13} />
        </a>
        <div className="user-card"><span className="user-avatar">IM</span><span><strong>Inventory manager</strong><small>Workspace admin</small></span></div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumbs"><span>Workspace</span><span className="slash">/</span><strong>{title}</strong></div>
          <div className="topbar-right">
            <span className="environment-tag"><i /> LOCAL ENVIRONMENT</span>
            <button className={`icon-button ${refreshing ? "spin" : ""}`} onClick={() => loadData(true)} disabled={refreshing} aria-label="Refresh data"><RefreshCw size={17} /></button>
            <span className="top-date">{new Intl.DateTimeFormat("en", { weekday: "short", month: "short", day: "numeric" }).format(new Date())}</span>
          </div>
        </header>

        <div className="page-content">
          {notice && <div className="toast" role="status"><Check size={17} /><span>{notice}</span><button onClick={() => setNotice("")} aria-label="Dismiss"><X size={15} /></button></div>}
          {loadError && <div className="alert" role="alert"><CircleAlert size={18} /><span>{loadError}</span><button onClick={() => loadData(true)}>Try again</button></div>}

          {activePage === "overview" && (
            <Overview
              loading={loading}
              products={data.products}
              inventory={data.inventory}
              movements={data.movements}
              lowStock={lowStock}
              totalUnits={totalUnits}
              productById={productById}
              warehouseById={warehouseById}
              onGoInventory={() => setActivePage("inventory")}
              onNewMovement={() => setModal("movement")}
            />
          )}
          {activePage === "inventory" && (
            <InventoryPage
              loading={loading}
              inventory={data.inventory}
              products={productById}
              warehouses={warehouseById}
              lowStock={lowStock}
              search={search}
              setSearch={setSearch}
              onNewMovement={() => setModal("movement")}
            />
          )}
          {activePage === "catalog" && (
            <CatalogPage
              loading={loading}
              products={filteredProducts}
              categories={categoryById}
              search={search}
              setSearch={setSearch}
              warehouses={data.warehouses}
              suppliers={data.suppliers}
              onNewProduct={() => setModal("product")}
              onNewCategory={() => setModal("category")}
              onNewWarehouse={() => setModal("warehouse")}
              onNewSupplier={() => setModal("supplier")}
            />
          )}
          {activePage === "operations" && (
            <OperationsPage
              loading={loading}
              movements={data.movements}
              products={productById}
              warehouses={warehouseById}
              onNewMovement={() => setModal("movement")}
            />
          )}
        </div>
      </main>
      {modal && (
        <CreateModal
          kind={modal}
          products={data.products}
          warehouses={data.warehouses}
          categories={data.categories}
          onClose={() => setModal("")}
          onSubmit={submitForm}
        />
      )}
    </div>
  );
}

function PageHeading({ eyebrow, title, description, children }) {
  return (
    <div className="page-heading">
      <div><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p></div>
      <div className="heading-actions">{children}</div>
    </div>
  );
}

function Overview(props) {
  const {
    loading, products, inventory, movements, lowStock, totalUnits,
    productById, warehouseById, onGoInventory, onNewMovement,
  } = props;
  return (
    <>
      <PageHeading eyebrow="INVENTORY OVERVIEW" title="Good afternoon" description="Here’s what’s happening across your inventory today.">
        <button className="button button-outline" onClick={onGoInventory}><Boxes size={16} /> View inventory</button>
        <button className="button button-primary" onClick={onNewMovement}><Plus size={17} /> Record movement</button>
      </PageHeading>
      <section className="stats-grid">
        <StatCard label="Total products" value={loading ? "—" : products.length} note="Catalog items" Icon={Package} tone="violet" />
        <StatCard label="Units on hand" value={loading ? "—" : quantity(totalUnits)} note={`Across ${inventory.length} locations`} Icon={Boxes} tone="blue" />
        <StatCard label="Needs attention" value={loading ? "—" : lowStock.length} note="At or below reorder point" Icon={CircleAlert} tone="amber" />
        <StatCard label="Recent movements" value={loading ? "—" : movements.length} note="Latest inventory activity" Icon={Activity} tone="green" />
      </section>
      <section className="dashboard-grid">
        <article className="panel">
          <PanelHeading title="Stock health" description="Items that may need replenishment" action={<button className="link-button" onClick={onGoInventory}>View inventory <ArrowUpRight size={14} /></button>} />
          {loading ? <Loading /> : lowStock.length ? (
            <TableWrap><table>
              <thead><tr><th>PRODUCT</th><th>LOCATION</th><th>ON HAND</th><th>REORDER AT</th><th>STATUS</th></tr></thead>
              <tbody>{lowStock.slice(0, 6).map((balance) => {
                const product = productById.get(balance.product_id);
                return <tr key={`${balance.product_id}-${balance.warehouse_id}`}>
                  <td><ProductCell product={product} /></td>
                  <td>{warehouseById.get(balance.warehouse_id)?.name || `Warehouse ${balance.warehouse_id}`}</td>
                  <td className="number">{quantity(balance.on_hand_quantity)} <small>{product?.unit}</small></td>
                  <td>{quantity(balance.reorder_point)}</td>
                  <td><Badge tone="warning">Reorder</Badge></td>
                </tr>;
              })}</tbody>
            </table></TableWrap>
          ) : <EmptyState icon={Check} title="Stock looks healthy" description="No products are below their reorder point." />}
        </article>
        <article className="panel">
          <PanelHeading title="Recent activity" description="Latest stock movements" action={<span className="count-pill">{movements.length} events</span>} />
          {loading ? <Loading /> : movements.length ? (
            <div className="activity-list">{movements.slice(0, 6).map((movement) => <MovementActivity key={movement.id} movement={movement} products={productById} warehouses={warehouseById} />)}</div>
          ) : <EmptyState icon={Clock3} title="Nothing here yet" description="Your stock movements will appear here." />}
        </article>
      </section>
      <div className="audit-note"><ShieldCheck size={16} /> Every stock change is saved with an auditable movement history.</div>
    </>
  );
}

function InventoryPage({ loading, inventory, products, warehouses, lowStock, search, setSearch, onNewMovement }) {
  const [filter, setFilter] = useState("all");
  const rows = inventory.filter((balance) => {
    const product = products.get(balance.product_id);
    const term = search.trim().toLowerCase();
    const matches = !term || product?.name.toLowerCase().includes(term) || product?.sku.toLowerCase().includes(term);
    const isLow = Number(balance.on_hand_quantity) <= Number(balance.reorder_point);
    return matches && (filter === "all" || isLow);
  });
  return (
    <>
      <PageHeading eyebrow="STOCK CONTROL" title="Inventory" description="Live quantities across your warehouse network.">
        <button className="button button-primary" onClick={onNewMovement}><Plus size={17} /> Record movement</button>
      </PageHeading>
      <div className="toolbar">
        <SearchInput value={search} onChange={setSearch} placeholder="Search product or SKU…" />
        <div className="segmented">
          <button className={filter === "all" ? "selected" : ""} onClick={() => setFilter("all")}>All stock <span>{inventory.length}</span></button>
          <button className={filter === "low" ? "selected" : ""} onClick={() => setFilter("low")}>Needs reorder <span>{lowStock.length}</span></button>
        </div>
      </div>
      <article className="panel table-panel">
        <PanelHeading title="Stock by location" description={`${rows.length} inventory records`} action={<span className="live-tag"><i /> Live from database</span>} />
        {loading ? <Loading /> : rows.length ? (
          <TableWrap><table>
            <thead><tr><th>PRODUCT</th><th>WAREHOUSE</th><th>ON HAND</th><th>RESERVED</th><th>AVAILABLE</th><th>REORDER POINT</th><th>STATUS</th></tr></thead>
            <tbody>{rows.map((balance) => {
              const product = products.get(balance.product_id);
              const onHand = Number(balance.on_hand_quantity);
              const reserved = Number(balance.reserved_quantity);
              const isLow = onHand <= Number(balance.reorder_point);
              return <tr key={`${balance.product_id}-${balance.warehouse_id}`}>
                <td><ProductCell product={product} /></td>
                <td><span className="warehouse-cell"><Warehouse size={15} />{warehouses.get(balance.warehouse_id)?.name || `Warehouse ${balance.warehouse_id}`}</span></td>
                <td className="number">{quantity(onHand)} <small>{product?.unit}</small></td>
                <td>{quantity(reserved)}</td><td className="number">{quantity(onHand - reserved)}</td>
                <td>{quantity(balance.reorder_point)}</td><td><Badge tone={isLow ? "warning" : "good"}>{isLow ? "Reorder" : "Healthy"}</Badge></td>
              </tr>;
            })}</tbody>
          </table></TableWrap>
        ) : <EmptyState icon={Boxes} title="No inventory records yet" description="Record a receipt to create the first balance for a product and warehouse." />}
      </article>
    </>
  );
}

function CatalogPage({ loading, products, categories, search, setSearch, warehouses, suppliers, onNewProduct, onNewCategory, onNewWarehouse, onNewSupplier }) {
  return (
    <>
      <PageHeading eyebrow="MASTER DATA" title="Product catalog" description="Manage products and the reference data behind your stock.">
        <button className="button button-outline" onClick={onNewCategory}><Plus size={16} /> Category</button>
        <button className="button button-primary" onClick={onNewProduct}><Plus size={17} /> Add product</button>
      </PageHeading>
      <div className="catalog-tools">
        <button className="quick-action" onClick={onNewWarehouse}><Warehouse size={17} /><span><strong>Add warehouse</strong><small>{warehouses.length} locations</small></span><Plus size={16} /></button>
        <button className="quick-action" onClick={onNewSupplier}><Truck size={17} /><span><strong>Add supplier</strong><small>{suppliers.length} suppliers</small></span><Plus size={16} /></button>
        <SearchInput value={search} onChange={setSearch} placeholder="Search products…" />
      </div>
      <article className="panel table-panel">
        <PanelHeading title="Products" description={`${products.length} catalog items`} action={<span className="count-pill">Synced with database</span>} />
        {loading ? <Loading /> : products.length ? (
          <TableWrap><table>
            <thead><tr><th>PRODUCT</th><th>CATEGORY</th><th>UNIT</th><th>UNIT COST</th><th>SELLING PRICE</th><th>STATUS</th></tr></thead>
            <tbody>{products.map((product) => <tr key={product.id}>
              <td><ProductCell product={product} /></td>
              <td>{categories.get(product.category_id)?.name || <span className="muted">Uncategorized</span>}</td>
              <td>{product.unit}</td><td>{money(product.unit_cost)}</td><td>{money(product.selling_price)}</td>
              <td><Badge tone={product.is_active ? "good" : "muted"}>{product.is_active ? "Active" : "Inactive"}</Badge></td>
            </tr>)}</tbody>
          </table></TableWrap>
        ) : <EmptyState icon={Package} title="No products yet" description="Add your first product to start tracking stock." action={<button className="button button-primary" onClick={onNewProduct}><Plus size={16} /> Add product</button>} />}
      </article>
    </>
  );
}

function OperationsPage({ loading, movements, products, warehouses, onNewMovement }) {
  return (
    <>
      <PageHeading eyebrow="MOVEMENT LEDGER" title="Stock operations" description="Receipts, dispatches, adjustments, and transfers in one place.">
        <button className="button button-primary" onClick={onNewMovement}><Plus size={17} /> Record movement</button>
      </PageHeading>
      <article className="panel table-panel">
        <PanelHeading title="Movement history" description="Most recent stock transactions" action={<span className="count-pill">{movements.length} recent events</span>} />
        {loading ? <Loading /> : movements.length ? (
          <TableWrap><table>
            <thead><tr><th>TYPE</th><th>PRODUCT</th><th>FROM</th><th>TO</th><th>QUANTITY</th><th>REFERENCE</th><th>WHEN</th></tr></thead>
            <tbody>{movements.map((movement) => {
              const meta = MOVEMENT_TYPES[movement.movement_type] || MOVEMENT_TYPES.adjustment;
              const Icon = meta.Icon;
              return <tr key={movement.id}>
                <td><span className={`movement-type ${meta.className}`}><Icon size={15} />{meta.label}</span></td>
                <td><ProductCell product={products.get(movement.product_id)} /></td>
                <td>{warehouseName(warehouses, movement.source_warehouse_id)}</td>
                <td>{warehouseName(warehouses, movement.destination_warehouse_id)}</td>
                <td className="number">{quantity(movement.quantity)}</td>
                <td>{movement.actor_reference || movement.reason || "—"}</td>
                <td>{dateTime(movement.occurred_at)}</td>
              </tr>;
            })}</tbody>
          </table></TableWrap>
        ) : <EmptyState icon={Clock3} title="No stock activity" description="Record a receipt to add inventory or dispatch stock." action={<button className="button button-primary" onClick={onNewMovement}><Plus size={16} /> Record movement</button>} />}
      </article>
      <div className="ledger-note"><ShieldCheck size={19} /><span><strong>Auditable by design</strong><small>Movement records and balance changes are committed in the same transaction.</small></span></div>
    </>
  );
}

function warehouseName(warehouses, id) {
  return id ? warehouses.get(id)?.name || `#${id}` : "—";
}

function StatCard({ label, value, note, Icon, tone }) {
  return <article className="stat-card"><span className={`stat-icon ${tone}`}><Icon size={19} /></span><div className="stat-label">{label}</div><div className="stat-value">{value}</div><div className="stat-note">{note}</div></article>;
}

function PanelHeading({ title, description, action }) {
  return <div className="panel-heading"><div><h2>{title}</h2><p>{description}</p></div>{action}</div>;
}

function TableWrap({ children }) {
  return <div className="table-scroll">{children}</div>;
}

function ProductCell({ product }) {
  return product ? <div className="product-cell"><span className="product-icon"><Package size={16} /></span><span><strong>{product.name}</strong><small>{product.sku}</small></span></div> : <span className="muted">Unknown product</span>;
}

function Badge({ tone, children }) {
  return <span className={`badge ${tone}`}><i />{children}</span>;
}

function MovementActivity({ movement, products, warehouses }) {
  const meta = MOVEMENT_TYPES[movement.movement_type] || MOVEMENT_TYPES.adjustment;
  const Icon = meta.Icon;
  const location = warehouseName(warehouses, movement.destination_warehouse_id || movement.source_warehouse_id);
  const prefix = movement.movement_type === "receipt" ? "+" : movement.movement_type === "dispatch" ? "−" : "";
  return <div className="activity-item"><span className={`activity-icon ${meta.className}`}><Icon size={15} /></span><span className="activity-copy"><strong>{meta.label} · {products.get(movement.product_id)?.name || "Product"}</strong><small>{location} · {dateTime(movement.occurred_at)}</small></span><span className={`activity-amount ${meta.className}`}>{prefix}{quantity(movement.quantity)}</span></div>;
}

function SearchInput({ value, onChange, placeholder }) {
  return <label className="search-input"><Search size={17} /><input value={value} onChange={(event) => onChange(event.target.value)} placeholder={placeholder} /></label>;
}

function EmptyState({ icon: Icon, title, description, action }) {
  return <div className="empty-state"><span className="empty-icon"><Icon size={21} /></span><strong>{title}</strong><p>{description}</p>{action}</div>;
}

function Loading() {
  return <div className="loading"><LoaderCircle className="spin" size={20} /><span>Loading live data…</span></div>;
}

function CreateModal({ kind, products, warehouses, categories, onClose, onSubmit }) {
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const [movementType, setMovementType] = useState("receipt");
  const [adjustmentDirection, setAdjustmentDirection] = useState("add");
  const labels = {
    product: ["New product", "Add an item to the product catalog."],
    category: ["New category", "Create a product category."],
    warehouse: ["New warehouse", "Add a stock location."],
    supplier: ["New supplier", "Add a supplier to your records."],
    movement: ["Record stock movement", "Update on-hand stock and record the transaction."],
  };
  const [title, description] = labels[kind];
  const adjustmentAdds = adjustmentDirection === "add";

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      await onSubmit(kind, new FormData(event.currentTarget));
    } catch (submitError) {
      setError(submitError.message || "Could not save this record.");
      setSaving(false);
    }
  }

  return (
    <div className="modal-backdrop" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <section className="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title">
        <div className="modal-header"><div><span className="modal-overline">DATABASE ACTION</span><h2 id="modal-title">{title}</h2><p>{description}</p></div><button className="close-button" onClick={onClose} aria-label="Close dialog"><X size={19} /></button></div>
        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            {kind === "product" && <>
              <Field label="Product name"><input name="name" required maxLength="200" placeholder="e.g. Cotton work gloves" /></Field>
              <div className="form-row"><Field label="SKU"><input name="sku" required maxLength="80" placeholder="e.g. GLV-100" /></Field><Field label="Unit"><input name="unit" required maxLength="40" placeholder="each, box, kg" /></Field></div>
              <Field label="Category"><select name="category_id" defaultValue=""><option value="">Uncategorized</option>{categories.map((item) => <option value={item.id} key={item.id}>{item.name}</option>)}</select></Field>
              <div className="form-row"><Field label="Unit cost"><input name="unit_cost" type="number" min="0" step="0.01" placeholder="0.00" /></Field><Field label="Selling price"><input name="selling_price" type="number" min="0" step="0.01" placeholder="0.00" /></Field></div>
              <Field label="Description"><textarea name="description" rows="2" placeholder="Optional product details" /></Field>
            </>}
            {kind === "category" && <><Field label="Category name"><input name="name" required maxLength="120" placeholder="e.g. Safety equipment" /></Field><Field label="Description"><textarea name="description" rows="3" placeholder="Optional category details" /></Field></>}
            {kind === "warehouse" && <><div className="form-row"><Field label="Warehouse code"><input name="code" required maxLength="40" placeholder="WH-NORTH" /></Field><Field label="Name"><input name="name" required maxLength="160" placeholder="North warehouse" /></Field></div><Field label="Location"><input name="location" placeholder="City, region or address" /></Field></>}
            {kind === "supplier" && <>
              <Field label="Supplier name"><input name="name" required maxLength="200" placeholder="Company name" /></Field>
              <div className="form-row"><Field label="Supplier code"><input name="code" maxLength="40" placeholder="Optional" /></Field><Field label="Contact name"><input name="contact_name" maxLength="160" placeholder="Optional" /></Field></div>
              <div className="form-row"><Field label="Email"><input name="email" type="email" maxLength="254" placeholder="name@company.com" /></Field><Field label="Phone"><input name="phone" maxLength="40" placeholder="Optional" /></Field></div>
              <Field label="Reliability score (0–100)"><input name="reliability_score" type="number" min="0" max="100" step="0.01" placeholder="Optional" /></Field>
            </>}
            {kind === "movement" && <>
              <Field label="Movement type"><select name="movement_type" value={movementType} onChange={(event) => setMovementType(event.target.value)}><option value="receipt">Receipt · add stock</option><option value="dispatch">Dispatch · remove stock</option><option value="transfer">Transfer · move stock</option><option value="adjustment">Adjustment · reconcile stock</option></select></Field>
              <Field label="Product"><select name="product_id" required defaultValue=""><option value="" disabled>Select a product</option>{products.filter((item) => item.is_active).map((item) => <option value={item.id} key={item.id}>{item.sku} — {item.name}</option>)}</select></Field>
              {movementType === "adjustment" && <Field label="Adjustment direction"><select value={adjustmentDirection} onChange={(event) => setAdjustmentDirection(event.target.value)}><option value="add">Add stock to warehouse</option><option value="remove">Remove stock from warehouse</option></select></Field>}
              <div className="form-row">
                {(movementType === "dispatch" || movementType === "transfer" || (movementType === "adjustment" && !adjustmentAdds)) && <Field label={movementType === "transfer" ? "From warehouse" : "Warehouse"}><WarehouseSelect name="source_warehouse_id" warehouses={warehouses} /></Field>}
                {(movementType === "receipt" || movementType === "transfer" || (movementType === "adjustment" && adjustmentAdds)) && <Field label={movementType === "transfer" ? "To warehouse" : "Warehouse"}><WarehouseSelect name="destination_warehouse_id" warehouses={warehouses} /></Field>}
              </div>
              <div className="form-row"><Field label="Quantity"><input name="quantity" type="number" min="0.001" step="0.001" required placeholder="0.000" /></Field><Field label="Recorded by"><input name="actor_reference" defaultValue="inventory-manager" maxLength="160" required /></Field></div>
              <Field label="Reason / reference"><input name="reason" placeholder="Optional note for the audit trail" /></Field>
              {products.filter((item) => item.is_active).length === 0 && <div className="form-hint warning"><CircleAlert size={15} /> Add a product before recording stock.</div>}
              {warehouses.filter((item) => item.is_active).length === 0 && <div className="form-hint warning"><CircleAlert size={15} /> Add an active warehouse before recording stock.</div>}
              {movementType === "dispatch" && <div className="form-hint"><ShieldCheck size={15} /> Dispatches cannot exceed available unreserved stock.</div>}
            </>}
            {error && <div className="form-error" role="alert"><CircleAlert size={16} />{error}</div>}
          </div>
          <div className="modal-footer"><button type="button" className="button button-outline" onClick={onClose}>Cancel</button><button type="submit" className="button button-primary" disabled={saving || (kind === "movement" && (!products.some((item) => item.is_active) || !warehouses.some((item) => item.is_active)))}>{saving ? <><LoaderCircle size={16} className="spin" /> Saving…</> : <><Check size={16} /> {kind === "movement" ? "Save movement" : `Create ${kind}`}</>}</button></div>
        </form>
      </section>
    </div>
  );
}

function WarehouseSelect({ name, warehouses }) {
  return <select name={name} required defaultValue=""><option value="" disabled>Select warehouse</option>{warehouses.filter((item) => item.is_active).map((item) => <option value={item.id} key={item.id}>{item.name}</option>)}</select>;
}

function Field({ label, children }) {
  return <label className="form-field"><span>{label}</span>{children}</label>;
}

export default App;
