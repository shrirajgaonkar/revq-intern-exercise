export function ProductHeader({ name, brand, imageUrl }) {
  return (
    <section className="product-header">
      <div>
        <p className="eyebrow">{brand}</p>
        <h1>{name}</h1>
      </div>
      {imageUrl ? (
        <img src={imageUrl} alt={name} />
      ) : (
        <div className="image-fallback">No image</div>
      )}
    </section>
  );
}
