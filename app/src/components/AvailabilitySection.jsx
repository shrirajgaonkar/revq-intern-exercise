function availabilityText(item) {
  if (item.totalPincodes == null) {
    return "Availability unavailable";
  }

  if (item.livePincodes === 0) {
    return `Out of stock in ${item.totalPincodes} pincodes`;
  }

  return `Live in ${item.livePincodes} of ${item.totalPincodes} pincodes`;
}

function AvailabilityCard({ item }) {
  return (
    <article className="platform-card">
      <h3>{item.platformName}</h3>
      <p>{availabilityText(item)}</p>
    </article>
  );
}

export function AvailabilitySection({ items }) {
  if (!Array.isArray(items) || !items.length) {
    return null;
  }

  return (
    <section>
      <h2>Availability</h2>
      <div className="platform-list">
        {items.map((item) => (
          <AvailabilityCard key={item.platformName} item={item} />
        ))}
      </div>
    </section>
  );
}
