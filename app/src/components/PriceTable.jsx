function formatCurrency(value) {
  if (value == null) {
    return "-";
  }

  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(value);
}

function formatDiscount(value) {
  if (value == null) {
    return "-";
  }

  return `${Math.round(value)}%`;
}

function PriceRow({ row }) {
  return (
    <tr>
      <td>{row.platformName}</td>
      <td>{formatCurrency(row.currentPrice)}</td>
      <td>{formatCurrency(row.mrp)}</td>
      <td>{formatDiscount(row.discountPercent)}</td>
    </tr>
  );
}

export function PriceTable({ rows }) {
  if (!Array.isArray(rows) || !rows.length) {
    return null;
  }

  return (
    <section>
      <h2>Price Comparison</h2>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Platform</th>
              <th>Current price</th>
              <th>MRP</th>
              <th>Discount</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <PriceRow key={row.platformName} row={row} />
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
