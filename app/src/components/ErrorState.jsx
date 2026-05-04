export function ErrorState({ message }) {
  return (
    <main className="state-shell">
      <h1>Could not load product</h1>
      <p>{message || "Something went wrong while fetching product data."}</p>
    </main>
  );
}
