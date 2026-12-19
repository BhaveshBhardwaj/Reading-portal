/** Rupee amounts: whole rupees when there are no paise. */
export function formatPrice(value: number): string {
  return value === 0
    ? "Free"
    : `₹${value.toLocaleString("en-IN", { minimumFractionDigits: Number.isInteger(value) ? 0 : 2 })}`;
}

/** The price of a book, or "Owned" once it has been bought. */
export function PriceTag({ price, owned }: { price: number; owned: boolean }) {
  if (price === 0) {
    return <span className="price price-free">Free</span>;
  }
  return owned ? (
    <span className="price price-owned">Purchased</span>
  ) : (
    <span className="price">{formatPrice(price)}</span>
  );
}
