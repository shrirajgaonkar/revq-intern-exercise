function formatTimestamp(value) {
  if (!value) {
    return "Not scraped yet";
  }

  return new Intl.DateTimeFormat("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

function TimestampRow({ item }) {
  return (
    <div>
      <dt>{item.platformName}</dt>
      <dd>{formatTimestamp(item.lastUpdated)}</dd>
    </div>
  );
}

export function TimestampInfo({ items }) {
  if (!Array.isArray(items) || !items.length) {
    return null;
  }

  return (
    <section>
      <h2>Last Scraped</h2>
      <dl className="timestamp-list">
        {items.map((item) => (
          <TimestampRow key={item.platformName} item={item} />
        ))}
      </dl>
    </section>
  );
}
