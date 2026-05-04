import { useEffect, useState } from "react";
import { AvailabilitySection } from "../components/AvailabilitySection.jsx";
import { EmptyState } from "../components/EmptyState.jsx";
import { ErrorState } from "../components/ErrorState.jsx";
import { LoadingState } from "../components/LoadingState.jsx";
import { PriceTable } from "../components/PriceTable.jsx";
import { ProductHeader } from "../components/ProductHeader.jsx";
import { TimestampInfo } from "../components/TimestampInfo.jsx";

const mockData = {
  product: {
    name: "Yogabar Protein Bar",
    brand: "Yogabar",
    image: "https://via.placeholder.com/150",
  },
  platforms: [
    {
      name: "Blinkit",
      price: 120,
      mrp: 150,
      discount: 20,
      availability: { live: 10, total: 20 },
      last_updated: new Date().toISOString(),
    },
    {
      name: "Zepto",
      price: 115,
      mrp: 150,
      discount: 23,
      availability: { live: 8, total: 20 },
      last_updated: new Date().toISOString(),
    },
    {
      name: "Instamart",
      price: 125,
      mrp: 150,
      discount: 17,
      availability: { live: 12, total: 20 },
      last_updated: new Date().toISOString(),
    },
  ],
};

function buildPriceRows(platforms) {
  return platforms.map((platform) => ({
    platformName: platform.name,
    currentPrice: platform.price ?? null,
    mrp: platform.mrp ?? null,
    discountPercent: platform.discount ?? null,
  }));
}

function buildAvailabilityItems(platforms) {
  return platforms.map((platform) => ({
    platformName: platform.name,
    livePincodes: platform.availability?.live ?? null,
    totalPincodes: platform.availability?.total ?? null,
  }));
}

function buildTimestampItems(platforms) {
  return platforms.map((platform) => ({
    platformName: platform.name,
    lastUpdated: platform.last_updated ?? null,
  }));
}

export function ProductPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    setTimeout(() => {
      setData(mockData);
      setLoading(false);
    }, 1000);
  }, []);

  if (loading) {
    return <LoadingState />;
  }

  if (error) {
    return <ErrorState message={error} />;
  }

  if (!data) {
    return <EmptyState />;
  }

  const platforms = Array.isArray(data.platforms) ? data.platforms : [];
  const priceRows = buildPriceRows(platforms);
  const availabilityItems = buildAvailabilityItems(platforms);
  const timestampItems = buildTimestampItems(platforms);

  return (
    <main className="page-shell">
      <ProductHeader
        name={data.product?.name ?? "Unknown product"}
        brand={data.product?.brand ?? "Unknown brand"}
        imageUrl={data.product?.image ?? ""}
      />
      <PriceTable rows={priceRows} />
      <AvailabilitySection items={availabilityItems} />
      <TimestampInfo items={timestampItems} />
    </main>
  );
}
